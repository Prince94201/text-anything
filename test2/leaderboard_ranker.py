#!/usr/bin/env python3
# Leaderboard ranking across all events with layered tiebreakers.

import pandas as pd
import openpyxl
from openpyxl.styles import PatternFill
import numpy as np
import sys
from typing import Tuple, List, Dict
from collections import defaultdict


def read_leaderboard_data(file_path: str) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Read two tables (points & spending) from Excel separated by a blank row."""
    try:
        df = pd.read_excel(file_path, header=None)
        header_row = df.iloc[0]
        round_cols, round_indices = [], []
        for i, val in enumerate(header_row):
            if isinstance(val, str) and val.startswith('R') and len(val) == 3:
                round_cols.append(val); round_indices.append(i)
        print(f"📋 Detected {len(round_cols)} rounds: {round_cols[0]} to {round_cols[-1]}")
        empty_rows = df[df.isna().all(axis=1)].index.tolist()
        if not empty_rows:
            raise ValueError("Could not find separator between points and spending tables")
        separator_index = empty_rows[0]
        points_data = {'Player': df.iloc[2:separator_index, 1].tolist()}
        for i, round_name in enumerate(round_cols):
            col_idx = round_indices[i]
            points_data[f'Event {i+1}'] = df.iloc[2:separator_index, col_idx].tolist()
        points_df = pd.DataFrame(points_data)
        spending_start = separator_index
        while spending_start < len(df) and df.iloc[spending_start].isna().all():
            spending_start += 1
        spending_start += 2
        spending_end = spending_start
        while spending_end < len(df) and not df.iloc[spending_end].isna().all():
            spending_end += 1
        spending_data = {'Player': df.iloc[spending_start:spending_end, 1].tolist()}
        for i, round_name in enumerate(round_cols):
            col_idx = round_indices[i]
            spending_data[f'Event {i+1}'] = df.iloc[spending_start:spending_end, col_idx].tolist()
        spending_df = pd.DataFrame(spending_data)
        points_df = points_df.dropna(subset=['Player']).reset_index(drop=True)
        spending_df = spending_df.dropna(subset=['Player']).reset_index(drop=True)
        print(f"✅ Loaded {len(points_df)} players")
        return points_df, spending_df
    except FileNotFoundError:
        raise FileNotFoundError(f"Excel file not found: {file_path}")
    except Exception as e:
        raise ValueError(f"Error reading Excel file: {str(e)}")


def clean_data(df: pd.DataFrame, is_spending: bool = False) -> pd.DataFrame:
    """Normalize values: points (DSQ/-/non-numeric → 0), spending → numeric 0 default."""
    cleaned = df.copy()
    event_columns = [c for c in cleaned.columns if c.startswith('Event')]
    for col in event_columns:
        if is_spending:
            cleaned[col] = pd.to_numeric(cleaned[col], errors='coerce').fillna(0)
        else:
            cleaned[col] = cleaned[col].replace(['DSQ', '-', 'dsq'], 0)
            cleaned[col] = pd.to_numeric(cleaned[col], errors='coerce').fillna(0)
    return cleaned


def calculate_total_points(points_df: pd.DataFrame) -> pd.Series:
    event_columns = [c for c in points_df.columns if c.startswith('Event')]
    return points_df[event_columns].sum(axis=1)


def calculate_total_spending(spending_df: pd.DataFrame) -> pd.Series:
    event_columns = [c for c in spending_df.columns if c.startswith('Event')]
    return spending_df[event_columns].sum(axis=1)


def apply_countback(tied_players_data: pd.DataFrame, event_columns: List[str]) -> Dict[str, float]:
    """Lexicographic comparison of each player's sorted (desc) event points."""
    result = {}
    for _, row in tied_players_data.iterrows():
        scores = [row[c] for c in event_columns]
        result[row['Player']] = tuple(sorted(scores, reverse=True))
    return result


def rank_players(points_df: pd.DataFrame, spending_df: pd.DataFrame) -> pd.DataFrame:
    points_players = set(points_df['Player'])
    spending_players = set(spending_df['Player'])
    if points_players != spending_players:
        print("Warning: Player name mismatch between points and spending tables")
        print(f"Only in points: {points_players - spending_players}")
        print(f"Only in spending: {spending_players - points_players}")
    points_df['Total_Points'] = calculate_total_points(points_df)
    spending_df['Total_Spending'] = calculate_total_spending(spending_df)
    merged_df = points_df.merge(
        spending_df[['Player', 'Total_Spending'] + [c for c in spending_df.columns if c.startswith('Event')]],
        on='Player',
        suffixes=('_Points', '_Spending')
    )
    event_columns_points = [c for c in points_df.columns if c.startswith('Event')]
    merged_df['Countback_Score'] = 0
    grouped = merged_df.groupby(['Total_Points', 'Total_Spending'])
    for (_, _), group in grouped:
        if len(group) > 1:
            cb = apply_countback(group, event_columns_points)
            for player, score_tuple in cb.items():
                merged_df.loc[merged_df['Player'] == player, 'Countback_Score'] = str(score_tuple)
    def cb_key(row):
        return (0,) if row['Countback_Score'] == 0 else eval(row['Countback_Score'])
    merged_df['_countback_tuple'] = merged_df.apply(cb_key, axis=1)
    sorted_df = merged_df.sort_values(
        by=['Total_Points', 'Total_Spending', '_countback_tuple', 'Player'],
        ascending=[False, True, False, True]
    )
    sorted_df['Rank'] = range(1, len(sorted_df) + 1)
    sorted_df = sorted_df.drop('_countback_tuple', axis=1)
    sorted_df['Alphabetical_Tie'] = False
    grouped = sorted_df.groupby(['Total_Points', 'Total_Spending', 'Countback_Score'])
    for _, group in grouped:
        if len(group) > 1:
            for idx in group.index:
                sorted_df.loc[idx, 'Alphabetical_Tie'] = True
    return sorted_df


def highlight_alphabetical_ties(output_file: str, tied_players: List[str]):
    wb = openpyxl.load_workbook(output_file)
    ws = wb.active
    red = PatternFill(start_color='FF0000', end_color='FF0000', fill_type='solid')
    player_col = 2
    for row in range(2, ws.max_row + 1):
        if ws.cell(row=row, column=player_col).value in tied_players:
            for col in range(1, ws.max_column + 1):
                ws.cell(row=row, column=col).fill = red
    wb.save(output_file)
    print(f"✅ Highlighted {len(tied_players)} alphabetically tied players in red")


def export_results(sorted_df: pd.DataFrame, output_file: str):
    points_cols = [c for c in sorted_df.columns if c.endswith('_Points') and c.startswith('Event')]
    spending_cols = [c for c in sorted_df.columns if c.endswith('_Spending') and c.startswith('Event')]
    cols = ['Rank', 'Player', 'Total_Points', 'Total_Spending'] + points_cols + spending_cols
    output_df = sorted_df[cols].copy()
    rename = { 'Total_Points': 'Total Points', 'Total_Spending': 'Total Spending' }
    for col in points_cols:
        event_num = col.split('_')[0] + ' ' + col.split('_')[1]
        rename[col] = f"{event_num} (Points)"
    for col in spending_cols:
        event_num = col.split('_')[0] + ' ' + col.split('_')[1]
        rename[col] = f"{event_num} (Spending)"
    output_df = output_df.rename(columns=rename)
    output_df.to_excel(output_file, index=False, engine='openpyxl')
    print(f"✅ Results exported to: {output_file}")
    tied = sorted_df[sorted_df['Alphabetical_Tie'] == True]['Player'].tolist()
    if tied:
        highlight_alphabetical_ties(output_file, tied)
        return tied
    return []


def print_summary(sorted_df: pd.DataFrame, tied_players: List[str]):
    print("\n" + "="*70)
    print("LEADERBOARD RANKING SUMMARY")
    print("="*70)
    print(f"\n📊 Total Players: {len(sorted_df)}")
    print(f"🏆 Unique Rank Positions: {sorted_df['Rank'].nunique()}")
    tied_groups = sorted_df.groupby(['Total_Points', 'Total_Spending']).size()
    tied_groups = tied_groups[tied_groups > 1]
    print(f"\n🔗 Tied Groups (same points & spending): {len(tied_groups)}")
    if len(tied_groups) > 0:
        print("\nTied Group Details:")
        for (points, spending), count in tied_groups.items():
            print(f"  • {count} players with {points:.1f} points and ${spending:.2f} spending")
    if tied_players:
        print(f"\n🔴 Alphabetically Tied Players (highlighted in red): {len(tied_players)}")
        for player in tied_players:
            rank = sorted_df[sorted_df['Player'] == player]['Rank'].values[0]
            points = sorted_df[sorted_df['Player'] == player]['Total_Points'].values[0]
            spending = sorted_df[sorted_df['Player'] == player]['Total_Spending'].values[0]
            print(f"  • Rank {rank}: {player} ({points:.1f} pts, ${spending:.2f})")
    else:
        print("\n✅ No unresolved ties - all players ranked uniquely!")
    print("\n" + "="*70)
    print("Top 10 Players:")
    print("="*70)
    top_10 = sorted_df.head(10)
    for _, row in top_10.iterrows():
        tie_marker = " 🔴" if row['Player'] in tied_players else ""
        print(f"  {int(row['Rank']):2d}. {row['Player']:30s} | {row['Total_Points']:6.1f} pts | ${row['Total_Spending']:8.2f}{tie_marker}")
    print("\n")


def main(input_file: str = "leaderboard.xlsx", output_file: str = "ranked_leaderboard.xlsx"):
    print("🏁 Starting Leaderboard Ranking System...")
    print(f"📂 Reading data from: {input_file}")
    try:
        points_df, spending_df = read_leaderboard_data(input_file)
        print(f"✅ Loaded {len(points_df)} players with {len(points_df.columns)-1} events")
        print("🧹 Cleaning data (converting DSQ and - to 0)...")
        points_df = clean_data(points_df, is_spending=False)
        spending_df = clean_data(spending_df, is_spending=True)
        print("🎯 Ranking players with tiebreaker system...")
        sorted_df = rank_players(points_df, spending_df)
        print(f"💾 Exporting results to: {output_file}")
        tied_players = export_results(sorted_df, output_file)
        print_summary(sorted_df, tied_players)
        print("✅ Ranking complete!")
    except FileNotFoundError as e:
        print(f"❌ Error: {e}")
        print(f"Please ensure '{input_file}' exists in the current directory.")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        input_file = sys.argv[1]
        output_file = sys.argv[2] if len(sys.argv) > 2 else "ranked_leaderboard.xlsx"
    else:
        input_file = "leaderboard.xlsx"
        output_file = "ranked_leaderboard.xlsx"
    main(input_file, output_file)

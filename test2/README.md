# Leaderboard Points Ranking System

Minimal script to rank players across 24 events with layered tiebreakers.

## Ranking Order
1. Total Points (desc)
2. Total Spending (asc)
3. Countback (compare sorted event scores)
4. Alphabetical (final fallback)

## Usage
```bash
python leaderboard_ranker.py leaderboard.xlsx
# or specify output
python leaderboard_ranker.py leaderboard.xlsx results.xlsx
```
Output: ranked_leaderboard.xlsx (or custom) with Rank, Player, totals, event points & spending.

## Excel Input Format
Two tables separated by a blank row.
Top: Player + 24 Event columns (points).  
Bottom: Player + 24 Event columns (spending).  
Values DSQ / - treated as 0.

## Countback Summary
For players tied on points & spending: lexicographic comparison of each player’s sorted (desc) event point list.

## Example CLI Summary (truncated)
```
🏁 Starting Leaderboard Ranking System...
✅ Loaded N players with 24 events
🎯 Ranking players with tiebreaker system...
✅ Results exported to: ranked_leaderboard.xlsx
```

## Alphabetical Ties
Players still identical after countback flagged; rows highlighted red.

## Requirements
```
pandas
openpyxl
numpy
```
Install: `pip install -r requirements.txt`

## Notes
- Assumes exactly 24 events.
- Player names must match in both tables.
- Data cleaned to numeric (non-numeric → 0 for points, → 0 for spending).

## Extend
Add new tiebreakers or metrics in rank_players(). See TIEBREAKER_PROPOSAL.md for optional consistency metric idea.
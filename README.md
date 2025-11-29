# Project Overview

This workspace contains two independent samples:
- test1: Geofence Vehicle Tracker (Node.js/Express)
- test2: Leaderboard Ranking System (Python/Pandas)

## test1: Geofence Vehicle Tracker
Minimal REST API to track vehicles and detect ENTER/EXIT events for predefined circular geofence zones.

- Tech: Node.js, Express
- Start: npm install && npm start (server on http://localhost:3000)
- Core endpoints:
  - POST /location → submit coordinates { vehicleId, latitude, longitude, timestamp }
  - GET  /vehicle/:vehicleId/status → current location & zone
  - GET  /zones → list configured zones
  - GET  /health → heartbeat
- Zones: edit src/config/zones.js (center lat/lng + radius km)
- Notes: in-memory state (reset on restart), validation enforced (lat/lng ranges, timestamp, vehicleId)
- Quick start: see test1/QUICK_START.md for copy/paste commands

## test2: Leaderboard Ranking System
Ranks players across 24 events with layered tiebreakers and exports to Excel.

- Tech: Python, Pandas, OpenPyXL, NumPy
- Install: pip install -r test2/requirements.txt
- Run:
  - python test2/leaderboard_ranker.py test2/leaderboard.xlsx
  - or python test2/leaderboard_ranker.py <input.xlsx> <output.xlsx>
- Ranking order:
  1. Total Points (desc)
  2. Total Spending (asc)
  3. Countback (sorted event scores lexicographic)
  4. Alphabetical fallback (rows highlighted red)
- Input format: Excel with two tables separated by a blank row (top: points, bottom: spending), 24 events; DSQ/- → 0
- Output: ranked_leaderboard.xlsx with Rank, Player, totals, event points & spending


# Geofence Vehicle Tracker

Minimal REST API to track vehicles and detect ENTER / EXIT events for predefined circular geofence zones.

## Features
- Process GPS location events (POST /location)
- Detect zone enter / exit transitions
- Retrieve current vehicle status (GET /vehicle/:vehicleId/status)
- List zones (GET /zones)
- Simple health check (GET /health)

## Quick Start
Refer to QUICK_START.md for full copy/paste commands and examples.

## Endpoints (Summary)
- POST /location  -> submit vehicle coordinates
- GET  /vehicle/:vehicleId/status -> current location & zone
- GET  /zones -> list configured zones
- GET  /health -> service heartbeat

## Zones Configuration
Edit src/config/zones.js to add / modify circular zones (center lat/lng + radius km).

## Validation Rules
- Latitude: -90 to 90
- Longitude: -180 to 180
- vehicleId: non-empty string
- timestamp: valid date string

## Behavior
- First location: optional ENTER event if inside a zone
- Zone change: EXIT (old) then ENTER (new)
- Outside all zones: currentZone null / "NO_ZONE"
- Unknown vehicle status request: 404

## Design
- In-memory Map for vehicle state (lost on restart)
- Haversine distance for circle inclusion
- No persistence, auth, or real-time streaming (prototype scope)

## Next Steps (Optional Enhancements)
Persistence, polygon zones, WebSockets, metrics, auth.
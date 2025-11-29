# Quick Start Guide

## Install & Run (30 seconds)

```bash
npm install
npm start
# Server http://localhost:3000
```

## Test the API (Copy & Paste)

### 1. Health Check
```bash
curl http://localhost:3000/health
```

### 2. View Available Zones
```bash
curl http://localhost:3000/zones
```

### 3. Send Vehicle Location (Enters Airport Zone)
```bash
curl -X POST http://localhost:3000/location \
  -H "Content-Type: application/json" \
  -d '{
    "vehicleId": "TAXI-001",
    "latitude": 40.6413,
    "longitude": -73.7781,
    "timestamp": "2025-11-27T10:00:00Z"
  }'
```

### 4. Check Vehicle Status
```bash
curl http://localhost:3000/vehicle/TAXI-001/status
```

### 5. Move Vehicle to Different Zone (Downtown)
```bash
curl -X POST http://localhost:3000/location \
  -H "Content-Type: application/json" \
  -d '{
    "vehicleId": "TAXI-001",
    "latitude": 40.7128,
    "longitude": -74.0060,
    "timestamp": "2025-11-27T10:30:00Z"
  }'
```

## Expected Behavior

✅ First location → ENTER event logged  
✅ Zone change → EXIT old zone then ENTER new zone  
✅ Outside zones → currentZone "NO_ZONE"  
✅ Invalid data → 400 with message  
✅ Unknown vehicle status → 404  

## Server Logs

Watch the terminal to see real-time geofence events:
```
[2025-11-27T10:00:00.100Z] [INFO] 🚗 GEOFENCE EVENT: Vehicle TAXI-001 ENTER Airport Zone
[2025-11-27T10:30:00.250Z] [INFO] 🚗 GEOFENCE EVENT: Vehicle TAXI-001 EXIT Airport Zone
[2025-11-27T10:30:00.251Z] [INFO] 🚗 GEOFENCE EVENT: Vehicle TAXI-001 ENTER Downtown
```

## Additional Notes
- State is in-memory: restart server → send POST /location again before status requests.
- Status endpoint requires at least one prior valid location event for that vehicleId.
- Validation: latitude (-90 to 90), longitude (-180 to 180), non-empty vehicleId, valid timestamp.
- Duplicate coordinate for same vehicle → warning log, no zone change events.
- Outside all zones: currentZone returns "NO_ZONE" (ENTER/EXIT only logged when crossing zone boundaries).
- Endpoints summary:
  - POST /location
  - GET /vehicle/:vehicleId/status
  - GET /zones
  - GET /health
- Modify zones in src/config/zones.js (center lat/lng + radius km).
- Typical workflow: POST location → (optional events) → GET status → repeat.
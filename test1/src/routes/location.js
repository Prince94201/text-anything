const express = require('express');
const router = express.Router();
const geofenceService = require('../services/GeofenceService');
const { validateLocationEvent, validateVehicleId } = require('../utils/validator');
const logger = require('../utils/logger');

router.post('/location', async (req, res) => {
  try {
    const { vehicleId, latitude, longitude, timestamp } = req.body;
    logger.info('Incoming location event', { vehicleId, latitude, longitude, timestamp });
    const validation = validateLocationEvent(req.body);
    if (!validation.isValid) return res.status(400).json({ success: false, error: validation.error });
    const result = await geofenceService.processLocationEvent(vehicleId, latitude, longitude, timestamp);
    return res.status(200).json({ success: true, data: { vehicleId, currentZone: result.currentZone || 'NO_ZONE', events: result.events, message: result.events.length ? `Zone transition detected: ${result.events.map(e => e.eventType).join(', ')}` : 'Location updated, no zone change' } });
  } catch (e) {
    logger.error('Error processing location event', { error: e.message, stack: e.stack });
    return res.status(500).json({ success: false, error: 'Internal server error processing location event' });
  }
});

router.get('/vehicle/:vehicleId/status', async (req, res) => {
  try {
    const { vehicleId } = req.params;
    logger.info(`Status requested for vehicle ${vehicleId}`);
    const validation = validateVehicleId(vehicleId);
    if (!validation.isValid) return res.status(400).json({ success: false, error: validation.error });
    const status = geofenceService.getVehicleStatus(vehicleId);
    if (!status) return res.status(404).json({ success: false, error: `Vehicle ${vehicleId} not found. No location data received yet.` });
    return res.status(200).json({ success: true, data: status });
  } catch (e) {
    logger.error('Error retrieving vehicle status', { error: e.message, stack: e.stack });
    return res.status(500).json({ success: false, error: 'Internal server error retrieving vehicle status' });
  }
});

router.get('/zones', (req, res) => {
  try { return res.status(200).json({ success: true, data: geofenceService.getAllZones() }); }
  catch (e) {
    logger.error('Error retrieving zones', { error: e.message, stack: e.stack });
    return res.status(500).json({ success: false, error: 'Internal server error retrieving zones' });
  }
});

module.exports = router;
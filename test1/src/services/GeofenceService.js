const { haversineDistance } = require('../utils/haversine');
const VehicleState = require('../models/VehicleState');
const zones = require('../config/zones');
const logger = require('../utils/logger');
class GeofenceService {
  constructor() { this.vehicleStates = new Map(); this.eventLog = []; }
  findZoneForLocation(latitude, longitude) {
    for (const z of zones) {
      if (haversineDistance(latitude, longitude, z.center.lat, z.center.lng) <= z.radius) return z.name;
    }
    return null;
  }
  async processLocationEvent(vehicleId, latitude, longitude, timestamp) {
    const newZone = this.findZoneForLocation(latitude, longitude);
    const state = this.vehicleStates.get(vehicleId);
    const events = [];
    if (!state) {
      logger.info(`First location event for vehicle ${vehicleId}`, { latitude, longitude, zone: newZone || 'NO_ZONE' });
      const s = new VehicleState(vehicleId, latitude, longitude, timestamp, newZone);
      this.vehicleStates.set(vehicleId, s);
      if (newZone) events.push(this.logEvent(vehicleId, newZone, 'ENTER', timestamp));
      return { events, currentZone: newZone };
    }
    const prevZone = state.currentZone;
    if (state.latitude === latitude && state.longitude === longitude) {
      logger.warn(`Duplicate location event received for vehicle ${vehicleId}`);
      state.update(latitude, longitude, timestamp, prevZone);
      return { events, currentZone: prevZone };
    }
    if (prevZone !== newZone) {
      if (prevZone) events.push(this.logEvent(vehicleId, prevZone, 'EXIT', timestamp));
      if (newZone) events.push(this.logEvent(vehicleId, newZone, 'ENTER', timestamp));
      logger.info(`Zone transition detected for vehicle ${vehicleId}`, { from: prevZone || 'NO_ZONE', to: newZone || 'NO_ZONE' });
    }
    state.update(latitude, longitude, timestamp, newZone);
    return { events, currentZone: newZone };
  }
  logEvent(vehicleId, zoneName, eventType, timestamp) {
    const e = { vehicleId, zoneName, eventType, timestamp, loggedAt: new Date().toISOString() };
    this.eventLog.push(e);
    logger.info(`🚗 GEOFENCE EVENT: Vehicle ${vehicleId} ${eventType} ${zoneName}`, { timestamp, eventType });
    return e;
  }
  getVehicleStatus(vehicleId) { const s = this.vehicleStates.get(vehicleId); return s ? s.toJSON() : null; }
  getVehicleEvents(vehicleId) { return this.eventLog.filter(e => e.vehicleId === vehicleId); }
  getAllZones() { return zones; }
}
module.exports = new GeofenceService();
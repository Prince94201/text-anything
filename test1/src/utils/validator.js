const config = require('../config');
function validateCoordinates(lat, lng) {
  if (typeof lat !== 'number' || typeof lng !== 'number' || isNaN(lat) || isNaN(lng)) return { isValid: false, error: 'Latitude and longitude must be numbers' };
  if (lat < config.validation.minLatitude || lat > config.validation.maxLatitude) return { isValid: false, error: `Latitude must be between ${config.validation.minLatitude} and ${config.validation.maxLatitude}` };
  if (lng < config.validation.minLongitude || lng > config.validation.maxLongitude) return { isValid: false, error: `Longitude must be between ${config.validation.minLongitude} and ${config.validation.maxLongitude}` };
  return { isValid: true };
}
function validateVehicleId(vehicleId) {
  if (!vehicleId || typeof vehicleId !== 'string' || vehicleId.trim() === '') return { isValid: false, error: 'Vehicle ID is required and must be a non-empty string' };
  return { isValid: true };
}
function validateTimestamp(timestamp) {
  if (!timestamp) return { isValid: false, error: 'Timestamp is required' };
  const date = new Date(timestamp);
  if (isNaN(date.getTime())) return { isValid: false, error: 'Invalid timestamp format' };
  return { isValid: true };
}
function validateLocationEvent(payload) {
  if (!payload || typeof payload !== 'object') return { isValid: false, error: 'Invalid payload format' };
  const { vehicleId, latitude, longitude, timestamp } = payload;
  const v = validateVehicleId(vehicleId); if (!v.isValid) return v;
  const c = validateCoordinates(latitude, longitude); if (!c.isValid) return c;
  const t = validateTimestamp(timestamp); if (!t.isValid) return t;
  return { isValid: true };
}
module.exports = { validateCoordinates, validateVehicleId, validateTimestamp, validateLocationEvent };
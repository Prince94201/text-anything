class VehicleState {
  constructor(vehicleId, latitude, longitude, timestamp, currentZone = null) {
    this.vehicleId = vehicleId;
    this.latitude = latitude;
    this.longitude = longitude;
    this.timestamp = timestamp;
    this.currentZone = currentZone;
    this.lastUpdated = new Date().toISOString();
  }
  update(latitude, longitude, timestamp, currentZone) {
    this.latitude = latitude;
    this.longitude = longitude;
    this.timestamp = timestamp;
    this.currentZone = currentZone;
    this.lastUpdated = new Date().toISOString();
  }
  toJSON() {
    return {
      vehicleId: this.vehicleId,
      latitude: this.latitude,
      longitude: this.longitude,
      timestamp: this.timestamp,
      currentZone: this.currentZone,
      lastUpdated: this.lastUpdated
    };
  }
}
module.exports = VehicleState;
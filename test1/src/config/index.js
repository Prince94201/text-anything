const config = { port: process.env.PORT || 3000, env: process.env.NODE_ENV || 'development', validation: { maxLatitude: 90, minLatitude: -90, maxLongitude: 180, minLongitude: -180 } };

module.exports = config;
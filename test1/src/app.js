const express = require('express');
const locationRoutes = require('./routes/location');
const logger = require('./utils/logger');

function createApp() {
  const app = express();

  app.use(express.json());

  app.use((req, res, next) => {
    logger.info(`${req.method} ${req.path}`, {
      ip: req.ip,
      userAgent: req.get('user-agent')
    });
    next();
  });

  app.get('/health', (req, res) => {
    res.status(200).json({
      success: true,
      message: 'Geofence Vehicle Tracker is running',
      timestamp: new Date().toISOString()
    });
  });

  app.use('/', locationRoutes);

  app.use((req, res) => {
    res.status(404).json({
      success: false,
      error: 'Endpoint not found'
    });
  });

  app.use((err, req, res, next) => {
    logger.error('Unhandled error', {
      error: err.message,
      stack: err.stack
    });

    res.status(500).json({
      success: false,
      error: 'Internal server error'
    });
  });

  return app;
}

module.exports = createApp;
const createApp = require('./app');
const config = require('./config');
const logger = require('./utils/logger');

function startServer() {
  const app = createApp();
  const port = config.port;

  const server = app.listen(port, () => {
    logger.info(`Geofence Vehicle Tracker started successfully`);
    logger.info(`Server listening on port ${port}`);
    logger.info(`Environment: ${config.env}`);
  });

  server.on('error', (error) => {
    if (error.code === 'EADDRINUSE') {
      logger.error(`Port ${port} is already in use`);
    } else {
      logger.error('Server error', { error: error.message, stack: error.stack });
    }
    process.exit(1);
  });

  process.on('SIGTERM', () => {
    logger.info('SIGTERM received: closing server');
    server.close(() => {
      logger.info('Server closed');
      process.exit(0);
    });
  });

  process.on('SIGINT', () => {
    logger.info('SIGINT received: closing server');
    server.close(() => {
      logger.info('Server closed');
      process.exit(0);
    });
  });

  return server;
}

startServer();
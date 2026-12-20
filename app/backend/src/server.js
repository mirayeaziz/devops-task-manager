const app = require('./app');
const { pool, migrate } = require('./db');
const logger = require('./logger');

const PORT = Number(process.env.PORT || 3000);

async function start() {
  // Retry DB connection (database container may still be starting)
  for (let attempt = 1; attempt <= 30; attempt++) {
    try {
      await migrate();
      break;
    } catch (err) {
      logger.warn({ attempt, err: err.message }, 'database not ready, retrying in 2s');
      if (attempt === 30) throw err;
      await new Promise((r) => setTimeout(r, 2000));
    }
  }
  const server = app.listen(PORT, () => logger.info({ port: PORT }, 'backend started'));

  const shutdown = () => {
    logger.info('shutting down');
    server.close(() => pool.end().then(() => process.exit(0)));
  };
  process.on('SIGTERM', shutdown);
  process.on('SIGINT', shutdown);
}

start().catch((err) => {
  logger.error({ err: err.message }, 'failed to start');
  process.exit(1);
});

// Structured JSON logs (one JSON object per line) -> easy to ship to Loki / ELK.
const pino = require('pino');

module.exports = pino({
  level: process.env.LOG_LEVEL || 'info',
  base: { service: 'taskmanager-backend' },
  timestamp: pino.stdTimeFunctions.isoTime,
});

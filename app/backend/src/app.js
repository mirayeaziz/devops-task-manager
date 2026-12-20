// Express app: auth (signup/login with bcrypt + JWT), tasks CRUD, /health, /metrics.
const express = require('express');
const helmet = require('helmet');
const bcrypt = require('bcryptjs');
const jwt = require('jsonwebtoken');
const { pool } = require('./db');
const logger = require('./logger');
const { register, metricsMiddleware, tasksCreated } = require('./metrics');
const { validateCredentials, validateTitle } = require('./validate');

const JWT_SECRET = process.env.JWT_SECRET;
if (!JWT_SECRET) {
  throw new Error('JWT_SECRET environment variable is required');
}

const app = express();
app.disable('x-powered-by');
app.use(helmet());
app.use(express.json({ limit: '10kb' }));
app.use(metricsMiddleware);

// Access log as JSON
app.use((req, res, next) => {
  const start = Date.now();
  res.on('finish', () => {
    if (req.path === '/metrics' || req.path === '/health') return;
    logger.info({ method: req.method, path: req.path, status: res.statusCode, ms: Date.now() - start }, 'request');
  });
  next();
});

// ---- Health & metrics ----
app.get('/health', async (req, res) => {
  try {
    await pool.query('SELECT 1');
    res.json({ status: 'ok', db: 'up' });
  } catch (err) {
    logger.error({ err: err.message }, 'health check failed');
    res.status(503).json({ status: 'error', db: 'down' });
  }
});

app.get('/metrics', async (req, res) => {
  res.set('Content-Type', register.contentType);
  res.end(await register.metrics());
});

// ---- Auth ----
function auth(req, res, next) {
  const header = req.headers.authorization || '';
  const token = header.startsWith('Bearer ') ? header.slice(7) : null;
  if (!token) return res.status(401).json({ error: 'Login required' });
  try {
    req.user = jwt.verify(token, JWT_SECRET);
    return next();
  } catch {
    return res.status(401).json({ error: 'Invalid or expired token' });
  }
}

function signToken(user) {
  return jwt.sign({ id: user.id, username: user.username }, JWT_SECRET, { expiresIn: '2h' });
}

app.post('/api/auth/signup', async (req, res, next) => {
  try {
    const error = validateCredentials(req.body);
    if (error) return res.status(400).json({ error });
    const { username, password } = req.body;
    const hash = await bcrypt.hash(password, 10);
    const { rows } = await pool.query(
      'INSERT INTO users (username, password_hash) VALUES ($1, $2) RETURNING id, username',
      [username, hash]
    );
    logger.info({ user: username }, 'user signed up');
    return res.status(201).json({ token: signToken(rows[0]), username });
  } catch (err) {
    if (err.code === '23505') return res.status(409).json({ error: 'Username already taken' });
    return next(err);
  }
});

app.post('/api/auth/login', async (req, res, next) => {
  try {
    const error = validateCredentials(req.body);
    if (error) return res.status(400).json({ error });
    const { username, password } = req.body;
    const { rows } = await pool.query('SELECT id, username, password_hash FROM users WHERE username = $1', [username]);
    if (rows.length === 0 || !(await bcrypt.compare(password, rows[0].password_hash))) {
      logger.warn({ user: username }, 'failed login');
      return res.status(401).json({ error: 'Wrong username or password' });
    }
    return res.json({ token: signToken(rows[0]), username });
  } catch (err) {
    return next(err);
  }
});

// ---- Tasks ----
app.get('/api/tasks', auth, async (req, res, next) => {
  try {
    const { rows } = await pool.query(
      'SELECT id, title, created_at FROM tasks WHERE user_id = $1 ORDER BY id DESC',
      [req.user.id]
    );
    res.json(rows);
  } catch (err) {
    next(err);
  }
});

app.post('/api/tasks', auth, async (req, res, next) => {
  try {
    const error = validateTitle(req.body && req.body.title);
    if (error) return res.status(400).json({ error });
    const { rows } = await pool.query(
      'INSERT INTO tasks (user_id, title) VALUES ($1, $2) RETURNING id, title, created_at',
      [req.user.id, req.body.title.trim()]
    );
    tasksCreated.inc();
    return res.status(201).json(rows[0]);
  } catch (err) {
    return next(err);
  }
});

app.delete('/api/tasks/:id', auth, async (req, res, next) => {
  try {
    const id = Number(req.params.id);
    if (!Number.isInteger(id)) return res.status(400).json({ error: 'Invalid id' });
    const { rowCount } = await pool.query('DELETE FROM tasks WHERE id = $1 AND user_id = $2', [id, req.user.id]);
    if (rowCount === 0) return res.status(404).json({ error: 'Task not found' });
    return res.status(204).end();
  } catch (err) {
    return next(err);
  }
});

// ---- Errors ----
// eslint-disable-next-line no-unused-vars
app.use((err, req, res, next) => {
  logger.error({ err: err.message }, 'unhandled error');
  res.status(500).json({ error: 'Internal server error' });
});

module.exports = app;

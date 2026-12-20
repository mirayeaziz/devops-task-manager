// Input validation (pure functions, unit tested in test/validate.test.js).
function validateCredentials(body) {
  const { username, password } = body || {};
  if (typeof username !== 'string' || !/^[a-zA-Z0-9_]{3,50}$/.test(username)) {
    return 'Username must be 3-50 letters, numbers or _';
  }
  if (typeof password !== 'string' || password.length < 6 || password.length > 100) {
    return 'Password must be 6-100 characters';
  }
  return null;
}

function validateTitle(title) {
  if (typeof title !== 'string' || title.trim().length === 0) return 'Title is required';
  if (title.length > 200) return 'Title must be at most 200 characters';
  return null;
}

module.exports = { validateCredentials, validateTitle };

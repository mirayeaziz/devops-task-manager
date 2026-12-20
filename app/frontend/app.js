// Frontend logic: talks to the backend REST API through Nginx (/api -> backend:3000).
const $ = (id) => document.getElementById(id);
let mode = 'login';

function token() { return localStorage.getItem('token'); }

async function api(path, options = {}) {
  const headers = { 'Content-Type': 'application/json' };
  if (token()) headers.Authorization = `Bearer ${token()}`;
  const res = await fetch(`/api${path}`, { ...options, headers });
  if (res.status === 401 && token()) { logout(); throw new Error('Session expired, please login again'); }
  if (res.status === 204) return null;
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || `Request failed (${res.status})`);
  return data;
}

function setMode(newMode) {
  mode = newMode;
  const isLogin = mode === 'login';
  $('auth-title').textContent = isLogin ? 'Login' : 'Sign up';
  $('auth-submit').textContent = isLogin ? 'Login' : 'Create account';
  $('switch-text').textContent = isLogin ? 'No account?' : 'Already have an account?';
  $('switch-mode').textContent = isLogin ? 'Sign up' : 'Login';
  $('auth-message').textContent = '';
}

function showApp() {
  const loggedIn = Boolean(token());
  $('auth-section').classList.toggle('hidden', loggedIn);
  $('tasks-section').classList.toggle('hidden', !loggedIn);
  $('user-box').classList.toggle('hidden', !loggedIn);
  $('current-user').textContent = localStorage.getItem('username') || '';
  if (loggedIn) loadTasks();
}

function logout() {
  localStorage.removeItem('token');
  localStorage.removeItem('username');
  showApp();
}

async function loadTasks() {
  const tasks = await api('/tasks');
  const list = $('task-list');
  list.innerHTML = '';
  tasks.forEach((t) => {
    const li = document.createElement('li');
    li.dataset.testid = 'task-item';
    li.setAttribute('data-testid', 'task-item');
    const span = document.createElement('span');
    span.textContent = t.title; // textContent -> safe against XSS
    const del = document.createElement('button');
    del.textContent = 'Delete';
    del.className = 'delete';
    del.setAttribute('data-testid', 'delete-task-btn');
    del.onclick = async () => { await api(`/tasks/${t.id}`, { method: 'DELETE' }); loadTasks(); };
    li.append(span, del);
    list.appendChild(li);
  });
  $('empty').classList.toggle('hidden', tasks.length > 0);
}

$('switch-mode').onclick = (e) => { e.preventDefault(); setMode(mode === 'login' ? 'signup' : 'login'); };

$('auth-form').onsubmit = async (e) => {
  e.preventDefault();
  const body = JSON.stringify({ username: $('username').value.trim(), password: $('password').value });
  try {
    const data = await api(mode === 'login' ? '/auth/login' : '/auth/signup', { method: 'POST', body });
    localStorage.setItem('token', data.token);
    localStorage.setItem('username', data.username);
    $('auth-form').reset();
    showApp();
  } catch (err) {
    $('auth-message').textContent = err.message;
  }
};

$('task-form').onsubmit = async (e) => {
  e.preventDefault();
  const title = $('task-title').value.trim();
  if (!title) return;
  await api('/tasks', { method: 'POST', body: JSON.stringify({ title }) });
  $('task-title').value = '';
  loadTasks();
};

$('logout-btn').onclick = logout;
setMode('login');
showApp();

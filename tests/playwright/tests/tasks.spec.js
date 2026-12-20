// UI tests for the main user flows: signup, login, add item, view list, delete item.
const { test, expect } = require('@playwright/test');

const user = `pw_${Date.now()}`;
const password = 'secret123';

async function signup(page) {
  await page.goto('/');
  await page.getByTestId('switch-mode').click();
  await page.getByTestId('username').fill(user);
  await page.getByTestId('password').fill(password);
  await page.getByTestId('auth-submit').click();
  await expect(page.getByTestId('task-input')).toBeVisible();
}

test.describe.configure({ mode: 'serial' });

test('user can sign up', async ({ page }) => {
  await signup(page);
  await expect(page.locator('#current-user')).toHaveText(user);
});

test('user can log in', async ({ page }) => {
  await page.goto('/');
  await page.getByTestId('username').fill(user);
  await page.getByTestId('password').fill(password);
  await page.getByTestId('auth-submit').click();
  await expect(page.getByTestId('task-input')).toBeVisible();
});

test('wrong password shows an error', async ({ page }) => {
  await page.goto('/');
  await page.getByTestId('username').fill(user);
  await page.getByTestId('password').fill('wrongpass');
  await page.getByTestId('auth-submit').click();
  await expect(page.getByTestId('auth-message')).toContainText('Wrong username or password');
});

test('user can add, view and delete tasks', async ({ page }) => {
  await page.goto('/');
  await page.getByTestId('username').fill(user);
  await page.getByTestId('password').fill(password);
  await page.getByTestId('auth-submit').click();

  await expect(page.getByTestId('task-input')).toBeVisible();
  const items = page.getByTestId('task-item');

  // add item (wait for each one to appear before adding the next)
  await page.getByTestId('task-input').fill('Write DevOps report');
  await page.getByTestId('add-task-btn').click();
  await expect(items).toHaveCount(1);
  await page.getByTestId('task-input').fill('Prepare for viva');
  await page.getByTestId('add-task-btn').click();

  // view list
  await expect(items).toHaveCount(2);
  await expect(page.getByTestId('task-list')).toContainText('Write DevOps report');

  // delete item
  await items.filter({ hasText: 'Prepare for viva' }).getByTestId('delete-task-btn').click();
  await expect(items).toHaveCount(1);
});

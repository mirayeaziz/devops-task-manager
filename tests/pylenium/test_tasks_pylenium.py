"""Pylenium UI test (Pylenium = a friendlier Python wrapper around Selenium).

Uses the `py` fixture provided by the pyleniumio pytest plugin.
Settings (headless Chrome) are in pylenium.json next to this file.
"""
import os
import time

BASE_URL = os.getenv("BASE_URL", "http://localhost:8080")


def test_login_add_and_view_task(py):
    user = f"py_{int(time.time())}"

    py.visit(BASE_URL)
    py.get('[data-testid="switch-mode"]').click()
    py.get('[data-testid="username"]').type(user)
    py.get('[data-testid="password"]').type("secret123")
    py.get('[data-testid="auth-submit"]').click()

    py.get('[data-testid="task-input"]').should().be_visible()
    py.get('[data-testid="task-input"]').type("Pylenium task")
    py.get('[data-testid="add-task-btn"]').click()

    py.get('[data-testid="task-list"]').should().contain_text("Pylenium task")

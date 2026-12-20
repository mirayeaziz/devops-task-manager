"""Selenium UI tests: signup, add item, view list, delete item (headless Chrome)."""
import os
import time

import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

BASE_URL = os.getenv("BASE_URL", "http://localhost:8080")


def tid(value):
    return (By.CSS_SELECTOR, f'[data-testid="{value}"]')


@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1280,900")
    remote = os.getenv("SELENIUM_REMOTE_URL")  # used by Jenkins (selenium/standalone-chrome)
    if remote:
        drv = webdriver.Remote(command_executor=remote, options=options)
    else:
        drv = webdriver.Chrome(options=options)  # Selenium Manager downloads the right driver
    yield drv
    drv.quit()


def test_signup_add_view_delete(driver):
    wait = WebDriverWait(driver, 15)
    user = f"se_{int(time.time())}"

    # signup
    driver.get(BASE_URL)
    wait.until(EC.element_to_be_clickable(tid("switch-mode"))).click()
    driver.find_element(*tid("username")).send_keys(user)
    driver.find_element(*tid("password")).send_keys("secret123")
    driver.find_element(*tid("auth-submit")).click()

    # add item
    task_input = wait.until(EC.visibility_of_element_located(tid("task-input")))
    task_input.send_keys("Selenium task")
    driver.find_element(*tid("add-task-btn")).click()

    # view list
    wait.until(EC.text_to_be_present_in_element(tid("task-list"), "Selenium task"))
    assert len(driver.find_elements(*tid("task-item"))) == 1

    # delete item
    driver.find_element(*tid("delete-task-btn")).click()
    wait.until(lambda d: len(d.find_elements(*tid("task-item"))) == 0)


def test_wrong_login_shows_error(driver):
    wait = WebDriverWait(driver, 15)
    driver.get(BASE_URL)
    wait.until(EC.visibility_of_element_located(tid("username"))).send_keys("nobody_here")
    driver.find_element(*tid("password")).send_keys("wrongpass")
    driver.find_element(*tid("auth-submit")).click()
    wait.until(EC.text_to_be_present_in_element(tid("auth-message"), "Wrong username or password"))

from __future__ import annotations

import logging
import re
from datetime import datetime
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions

from db.defect_logger import DefectLogger
from utils.logger import configure_logging


LOGGER = logging.getLogger(__name__)


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption("--browser", action="store", default="chrome", choices=["chrome", "firefox", "edge"])
    parser.addoption("--base-url", action="store", default="https://www.saucedemo.com")
    parser.addoption("--headless", action="store_true", default=False)
    parser.addoption(
        "--slowmo",
        action="store",
        default=0,
        type=float,
        help="Seconds to pause after browser actions for visual demos.",
    )


def pytest_configure(config: pytest.Config) -> None:
    configure_logging()
    DefectLogger()


@pytest.fixture
def base_url(pytestconfig: pytest.Config) -> str:
    return str(pytestconfig.getoption("--base-url")).rstrip("/")


@pytest.fixture
def driver(pytestconfig: pytest.Config):
    browser = pytestconfig.getoption("--browser")
    headless = pytestconfig.getoption("--headless")
    slowmo = pytestconfig.getoption("--slowmo")

    if browser == "chrome":
        options = ChromeOptions()
        if headless:
            options.add_argument("--headless=new")
        options.add_argument("--window-size=1440,900")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-save-password-bubble")
        options.add_experimental_option(
            "prefs",
            {
                "credentials_enable_service": False,
                "profile.password_manager_enabled": False,
                "profile.password_manager_leak_detection": False,
            },
        )
        web_driver = webdriver.Chrome(options=options)
    elif browser == "firefox":
        options = FirefoxOptions()
        if headless:
            options.add_argument("-headless")
        options.set_preference("signon.rememberSignons", False)
        options.set_preference("signon.autofillForms", False)
        options.set_preference("signon.management.page.breach-alerts.enabled", False)
        web_driver = webdriver.Firefox(options=options)
        web_driver.set_window_size(1440, 900)
    else:
        options = EdgeOptions()
        if headless:
            options.add_argument("--headless=new")
        options.add_argument("--window-size=1440,900")
        options.add_argument("--disable-save-password-bubble")
        options.add_experimental_option(
            "prefs",
            {
                "credentials_enable_service": False,
                "profile.password_manager_enabled": False,
                "profile.password_manager_leak_detection": False,
            },
        )
        web_driver = webdriver.Edge(options=options)

    web_driver.implicitly_wait(0)
    web_driver.slowmo_delay = slowmo
    yield web_driver
    web_driver.quit()


def _safe_filename(nodeid: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", nodeid).strip("_")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    outcome = yield
    report = outcome.get_result()

    if report.passed or report.when not in {"setup", "call"}:
        return

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    screenshot_path = None
    driver = item.funcargs.get("driver")

    if driver is not None:
        screenshot_dir = Path("reports/screenshots")
        screenshot_dir.mkdir(parents=True, exist_ok=True)
        screenshot_file = screenshot_dir / f"{_safe_filename(item.nodeid)}_{timestamp}.png"
        try:
            driver.save_screenshot(str(screenshot_file))
            screenshot_path = str(screenshot_file)
        except Exception as exc:  # pragma: no cover - defensive logging path
            LOGGER.exception("Unable to capture screenshot for %s: %s", item.nodeid, exc)

    error_message = getattr(report, "longreprtext", str(report.longrepr))
    LOGGER.error("Test failed: %s", item.nodeid)
    DefectLogger().log_failure(
        test_name=item.nodeid,
        error_message=error_message,
        screenshot_path=screenshot_path,
    )

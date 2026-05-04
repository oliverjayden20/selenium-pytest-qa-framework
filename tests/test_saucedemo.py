from __future__ import annotations

import pytest

from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage


STANDARD_USER = "standard_user"
VALID_PASSWORD = "secret_sauce"


@pytest.fixture
def login_page(driver, base_url) -> LoginPage:
    page = LoginPage(driver)
    page.load(base_url)
    assert page.is_loaded(), "Login page did not load"
    return page


@pytest.fixture
def inventory_page(login_page) -> InventoryPage:
    login_page.login(STANDARD_USER, VALID_PASSWORD)
    page = InventoryPage(login_page.driver)
    assert page.is_loaded(), "Inventory page did not load after login"
    return page


@pytest.mark.smoke
def test_valid_login(login_page) -> None:
    login_page.login(STANDARD_USER, VALID_PASSWORD)
    inventory_page = InventoryPage(login_page.driver)

    assert "inventory.html" in inventory_page.current_url
    assert inventory_page.title() == "Products"


@pytest.mark.regression
def test_invalid_login(login_page) -> None:
    login_page.login("locked_out_user", VALID_PASSWORD)

    assert "saucedemo.com" in login_page.current_url
    assert "Epic sadface: Sorry, this user has been locked out." in login_page.error_message()


@pytest.mark.smoke
def test_add_item_to_cart(inventory_page) -> None:
    inventory_page.add_backpack_to_cart()

    assert inventory_page.cart_badge_count() == "1"


@pytest.mark.regression
def test_logout(inventory_page) -> None:
    inventory_page.logout()
    login_page = LoginPage(inventory_page.driver)

    assert "saucedemo.com" in login_page.current_url
    assert login_page.is_loaded()

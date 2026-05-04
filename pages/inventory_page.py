from __future__ import annotations

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage


class InventoryPage(BasePage):
    TITLE = (By.CSS_SELECTOR, "[data-test='title']")
    CART_BADGE = (By.CSS_SELECTOR, "[data-test='shopping-cart-badge']")
    ADD_BACKPACK_BUTTON = (By.ID, "add-to-cart-sauce-labs-backpack")
    REMOVE_BACKPACK_BUTTON = (By.ID, "remove-sauce-labs-backpack")
    MENU_BUTTON = (By.ID, "react-burger-menu-btn")
    LOGOUT_LINK = (By.ID, "logout_sidebar_link")
    LOGIN_BUTTON = (By.ID, "login-button")

    def title(self) -> str:
        return self.text_of(self.TITLE)

    def add_backpack_to_cart(self) -> None:
        add_button = self.find_clickable(self.ADD_BACKPACK_BUTTON)
        self.driver.execute_script("arguments[0].click();", add_button)
        self.pause()
        self.wait.until(EC.visibility_of_element_located(self.CART_BADGE))
        self.wait.until(EC.visibility_of_element_located(self.REMOVE_BACKPACK_BUTTON))

    def cart_badge_count(self) -> str:
        return self.text_of(self.CART_BADGE)

    def logout(self) -> None:
        menu_button = self.find_clickable(self.MENU_BUTTON)
        self.driver.execute_script("arguments[0].click();", menu_button)
        self.pause()
        logout_link = self.wait.until(EC.element_to_be_clickable(self.LOGOUT_LINK))
        self.driver.execute_script("arguments[0].click();", logout_link)
        self.pause()
        self.wait.until(EC.visibility_of_element_located(self.LOGIN_BUTTON))

    def is_loaded(self) -> bool:
        return self.is_visible(self.TITLE)

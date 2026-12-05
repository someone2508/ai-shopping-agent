"""Playwright-backed tools. Every operation uses the visible website UI."""

import json
import os
from pathlib import Path
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

ARTIFACTS = Path("artifacts")
ARTIFACTS.mkdir(exist_ok=True)

class BrowserTools:
    def __init__(self, page):
        self.page = page
        self.step_number = 0
        self.timeout_ms = int(os.getenv("BROWSER_TIMEOUT_MS", "10000"))

    def _snapshot(self, action_name, result):
        self.step_number += 1
        screenshot_path = ARTIFACTS / f"step_{self.step_number:02d}_{action_name}.jpg"
        self.page.screenshot(path=str(screenshot_path), type="jpeg", quality=55, full_page=False)
        state = self.page.evaluate("""() => {
          const cards = [...document.querySelectorAll('[data-testid="product-card"]')].map(card => ({
            id: card.dataset.productId,
            name: card.querySelector('.product-name')?.innerText || '',
            price: card.querySelector('.price')?.innerText || '',
            rating: card.querySelector('.rating')?.innerText || '',
            specs: card.querySelector('.specs')?.innerText || ''
          }));
          const detail = document.querySelector('[data-testid="product-detail"]');
          return {
            title: document.title,
            url: location.href,
            heading: document.querySelector('h1')?.innerText || '',
            resultCount: document.querySelector('#result-count')?.innerText || '',
            products: cards,
            detail: detail ? {
              id: detail.dataset.productId,
              name: document.querySelector('[data-testid="detail-name"]')?.innerText || '',
              price: document.querySelector('.detail-price')?.innerText || '',
              rating: document.querySelector('.large.rating')?.innerText || '',
              ram: document.querySelector('[data-testid="detail-ram"]')?.innerText || '',
              storage: document.querySelector('[data-testid="detail-storage"]')?.innerText || '',
              processor: document.querySelector('[data-testid="detail-processor"]')?.innerText || ''
            } : null
          };
        }""")
        payload = {
            "action": action_name,
            "result": result,
            "page_state": state,
            "screenshot": str(screenshot_path)
        }
        return payload

    def inspect_page(self):
        return self._snapshot("inspect_page", "Current browser state inspected.")

    def search_products(self, query):
        query = str(query).strip()
        if not query or len(query) > 100:
            raise ValueError("Search query must contain 1–100 characters.")
        self.page.goto(self.page.url.split("/product/")[0], wait_until="domcontentloaded", timeout=self.timeout_ms)
        self.page.get_by_label("Search products").fill(query)
        self.page.get_by_role("button", name="Search", exact=True).click()
        self.page.locator("#result-count").wait_for(state="visible", timeout=self.timeout_ms)
        count_text = self.page.locator("#result-count").inner_text()
        return self._snapshot("search_products", f"Searched for '{query}'. {count_text}")

    def apply_filters(self, max_price=None, min_ram_gb=None, min_ssd_gb=None, min_rating=None):
        self._ensure_results_page()
        values = {
            "max-price": max_price,
            "min-ram": min_ram_gb,
            "min-storage": min_ssd_gb,
            "min-rating": min_rating,
        }
        for element_id, value in values.items():
            locator = self.page.locator(f"#{element_id}")
            locator.fill("" if value is None else str(value))
        self.page.get_by_role("button", name="Apply filters", exact=True).click()
        self.page.locator("#result-count").wait_for(state="visible", timeout=self.timeout_ms)
        return self._snapshot("apply_filters", "Applied the requested price, RAM, SSD and rating filters.")

    def open_product(self, product_id):
        product_id = str(product_id).strip()
        if not product_id.startswith("LAP-"):
            raise ValueError("Invalid product ID. Use an ID shown in the catalogue.")
        self._ensure_results_page()
        card = self.page.locator(f'[data-testid="product-card"][data-product-id="{product_id}"]')
        if card.count() != 1:
            raise ValueError(f"Product {product_id} is not present in the current results.")
        card.get_by_test_id("details-link").click()
        self.page.get_by_test_id("product-detail").wait_for(state="visible", timeout=self.timeout_ms)
        return self._snapshot("open_product", f"Opened product details for {product_id}.")

    def back_to_results(self):
        if "/product/" in self.page.url:
            self.page.get_by_test_id("back-link").click()
            self.page.locator("#product-grid").wait_for(state="visible", timeout=self.timeout_ms)
        return self._snapshot("back_to_results", "Returned to the product results page.")

    def _ensure_results_page(self):
        if "/product/" in self.page.url:
            raise ValueError("You are on a product detail page. Call back_to_results before searching or filtering.")

    def execute(self, name, arguments):
        dispatch = {
            "inspect_page": lambda: self.inspect_page(),
            "search_products": lambda: self.search_products(**arguments),
            "apply_filters": lambda: self.apply_filters(**arguments),
            "open_product": lambda: self.open_product(**arguments),
            "back_to_results": lambda: self.back_to_results(),
        }
        if name not in dispatch:
            raise ValueError(f"Tool not allowed: {name}")
        return dispatch[name]()

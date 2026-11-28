import csv

from playwright.sync_api import TimeoutError as PlaywrightTimeout
from playwright.sync_api import expect, sync_playwright

STORE_URL = "https://webscraper.io/test-sites/e-commerce/more/computers/laptops"

with open("laptops.csv", encoding="utf-8") as file:
    csv_rows = len(list(csv.DictReader(file)))

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(headless=False)
    page = browser.new_page()
    page.goto(STORE_URL)

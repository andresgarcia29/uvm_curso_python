import csv

from playwright.sync_api import TimeoutError as PlaywrightTimeout
from playwright.sync_api import expect, sync_playwright

STORE_URL = "https://webscraper.io/test-sites/e-commerce/more/computers/laptops"
CSV_PATH = "laptops.csv"
FIELDS = ["nombre", "precio", "descripcion"]

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(headless=False)
    page = browser.new_page()
    page.goto(STORE_URL)

    more_button = page.locator("a.ecomerce-items-scroll-more")
    while more_button.is_visible():
        try:
            more_button.click(timeout=2000)
        except PlaywrightTimeout:
            break

    cards = page.locator("div.thumbnail")
    products = [
        {
            "nombre": card.locator("a.title").get_attribute("title"),
            "precio": card.locator("h4.price").inner_text(),
            "descripcion": card.locator("p.description").inner_text(),
        }
        for card in cards.all()
    ]

    with open(CSV_PATH, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(products)

    with open(CSV_PATH, encoding="utf-8") as file:
        csv_rows = len(list(csv.DictReader(file)))

    expect(cards).to_have_count(csv_rows)

    page.screenshot(path="evidencia.png", full_page=True)
    browser.close()

print(f"Prueba superada: {csv_rows} productos en el CSV y en la tienda")

"""Re-render the GEO 493 / GEO 378 project graphics from graphics.html.

    python scripts/graphics/render.py
    python scripts/optimize_images.py scripts/graphics/*.png --max 1600

Needs Playwright with Chromium (pip install playwright && playwright install chromium).
"""
import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

HERE = Path(__file__).parent
CHARTS = {
    "g493a": "Projects_GEO493_Utilization",
    "g493b": "Projects_GEO493_DemandVsSpace",
    "g378a": "Projects_GEO378_SalesTax",
    "g378b": "Projects_GEO378_BudgetGap",
}

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 1600, "height": 1000})
        await page.goto((HERE / "graphics.html").resolve().as_uri())
        await page.wait_for_timeout(500)
        for el, name in CHARTS.items():
            await page.locator("#" + el).screenshot(path=str(HERE / f"{name}.png"))
            print("wrote", name)
        await browser.close()

asyncio.run(main())

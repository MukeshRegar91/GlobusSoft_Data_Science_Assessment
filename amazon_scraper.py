from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime
import time
import random  # New import for human-like delays

def scrape_amazon_laptops():
    print("Launching real Chrome browser instance via Selenium...")
    
    # 1. Configure Chrome options to look completely human
    chrome_options = Options()
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    
    # Automatically install and manage the correct driver version
    driver_service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=driver_service, options=chrome_options)
    
    # Extra layer of stealth to bypass detection
    driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
        "source": "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
    })

    # Master list to accumulate ALL laptops across ALL pages
    all_laptop_data = []
    
    try:
        # 2. Multi-Page Loop (Scrapes Pages 1 to 7)
        total_pages = 7
        for page in range(1, total_pages + 1):
            print(f"\n--- 📄 SCRAPING PAGE {page} OF {total_pages} ---")
            
            # Dynamically inject the page number parameter into the Amazon URL
            URL = f"https://www.amazon.in/s?k=laptop&page={page}"
            print(f"Navigating to: {URL}")
            driver.get(URL)
            
            # Allow elements, images, and prices sufficient time to render
            time.sleep(5)
            
            # Pass the fully rendered page source to BeautifulSoup
            raw_html = driver.page_source
            soup = BeautifulSoup(raw_html, "html.parser")
            
            # Isolate individual product blocks
            products = soup.find_all("div", {"data-component-type": "s-search-result"})
            print(f"Found {len(products)} product containers on Page {page}.")

            # 3. Inner Extraction Loop
            for product in products:
                try:
                    # A) Title
                    title_element = product.find("h2", class_="a-size-medium")
                    title = title_element.text.strip() if title_element else "N/A"

                    # B) Price
                    price_element = product.find("span", class_="a-price-whole")
                    price = price_element.text.strip() if price_element else "N/A"

                    # C) Rating
                    rating_element = product.find("span", class_="a-icon-alt")
                    rating = rating_element.text.split()[0] if rating_element else "N/A"

                    # D) Image URL
                    image_element = product.find("img", class_="s-image")
                    image_url = image_element["src"] if image_element else "N/A"

                    # E) Ad vs Organic Detection
                    sponsored_tag = product.find("span", class_="a-color-secondary")
                    if sponsored_tag and "Sponsored" in sponsored_tag.text:
                        result_type = "Ad"
                    else:
                        result_type = "Organic"

                    # Append dictionary directly into our master accumulator list
                    all_laptop_data.append({
                        "Title": title,
                        "Price": price,
                        "Rating": rating,
                        "Image_URL": image_url,
                        "Result_Type": result_type
                    })

                except Exception:
                    continue
            
            # 4. Anti-Bot Throttling Policy
            # If we aren't on the final page, pause randomly to mimic human reading speed
            if page < total_pages:
                wait_time = random.uniform(4, 8)
                print(f"Page {page} complete. Sleeping for {wait_time:.2f} seconds to mimic real browsing behaviour...")
                time.sleep(wait_time)

        # 5. Save all aggregated results to a single Spreadsheet
        if all_laptop_data:
            df = pd.DataFrame(all_laptop_data)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"amazon_laptops_multi_page_{timestamp}.csv"
            
            df.to_csv(output_filename, index=False)
            print(f"\n🚀 Mission Accomplished! Total items extracted: {len(all_laptop_data)}")
            print(f"Dataset successfully compiled and saved to: {output_filename}")
        else:
            print("No data extracted across any pages. Verify DOM structural selectors.")

    finally:
        print("\nClosing automated browser instance safely...")
        driver.quit()

if __name__ == "__main__":
    scrape_amazon_laptops()
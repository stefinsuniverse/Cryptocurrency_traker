import pandas as pd
import time
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import os

# --- Configuration ---
COIN_MARKET_CAP_URL = 'https://coinmarketcap.com/'
OUTPUT_FILENAME = 'crypto_prices_log.csv'
MAX_COINS_TO_SCRAPE = 10 

def setup_driver(headless=True):
    """
    Sets up the Selenium Chrome WebDriver.
    """
    print("Setting up Chrome WebDriver...")
    chrome_options = Options()
    
    if headless:
        chrome_options.add_argument("--headless")
    

    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("window-size=1920,1080")
    
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    print("Driver setup complete.")
    return driver

def scrape_data(driver):
    """
    Scrapes the CoinMarketCap table data using the corrected XPaths.
    """
    print(f"Navigating to {COIN_MARKET_CAP_URL}...")
    driver.get(COIN_MARKET_CAP_URL)
    

    print("Waiting 10 seconds for page to load dynamic content...")
    time.sleep(10) 

    data_list = []
    
    try:
      
        rows = driver.find_elements(By.XPATH, '//table/tbody/tr')
        print(f"Found {len(rows)} potential table rows.")
    except Exception as e:
        print(f"Error locating table rows (//table/tbody/tr): {e}")
        return []

    
    for i, row in enumerate(rows):
        if i >= MAX_COINS_TO_SCRAPE:
            break

        try:
        
            rank_element = row.find_element(By.XPATH, './td[2]')
            rank = rank_element.text.split('\n')[0].strip()
            
            
            name_and_symbol_text = row.find_element(By.XPATH, './td[3]').text.split('\n')
            name = name_and_symbol_text[0].strip()
            symbol = name_and_symbol_text[1].strip() if len(name_and_symbol_text) > 1 else 'N/A'
            
            #
            try:
                price = row.find_element(By.XPATH, './td[4]/div/a/span').text
            except:
            
                price = row.find_element(By.XPATH, './td[4]').text

        
            change_24h = row.find_element(By.XPATH, './td[5]').text
            
           
            market_cap = row.find_element(By.XPATH, './td[7]').text

    
            coin_data = {
                'Timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'Rank': rank,
                'Name': name,
                'Symbol': symbol,
                'Price': price,
                '24h_Change': change_24h,
                'Market_Cap': market_cap,
            }
            data_list.append(coin_data)
            print(f"Scraped: Rank {rank}, Name {name}, Price {price}")

        except Exception as e:
          
            print(f"Could not scrape data for row {i+1}. Skipping. Error: {e}")
            continue
            
    return data_list

def save_to_csv(new_data):
    """
    Processes the scraped data and saves it to a CSV file, enabling Historical Logging.
    """
    if not new_data:
        print("No data to save.")
        return


    df_new = pd.DataFrame(new_data)
    
    for col in ['Price', 'Market_Cap']:
        df_new[col] = df_new[col].astype(str).str.replace('$', '', regex=False).str.replace(',', '', regex=False)
    

    if os.path.exists(OUTPUT_FILENAME):
        print(f"\nAppending new data to {OUTPUT_FILENAME}...")
        
        
        df_existing = pd.read_csv(OUTPUT_FILENAME)
        
        
        df_combined = pd.concat([df_existing, df_new], ignore_index=True)
        
        df_combined.to_csv(OUTPUT_FILENAME, index=False, mode='w')
    else:
        print(f"\nCreating new file: {OUTPUT_FILENAME}...")
        df_new.to_csv(OUTPUT_FILENAME, index=False)
        
    print(f"Data successfully saved to {OUTPUT_FILENAME}")
 
    print("\n--- Latest Scraped Data Snippet ---")
    print(df_new.head())
    print("------------------------------------------")


def main():
    """Main execution function for the Price Tracker."""
    driver = None
    try:
        
        driver = setup_driver(headless=True) 
        
        scraped_data = scrape_data(driver)
        
        save_to_csv(scraped_data)
        
    except Exception as e:
        print(f"\nAn unexpected error occurred in the main process: {e}")
        
    finally:
        if driver:
            print("\nClosing WebDriver.")
            driver.quit()

if __name__ == "__main__":
    main()

fig = px.bar()

output_html_file = 'public/crypto_dashboard.html'
fig.write_html(output_html_file, full_html=True, include_plotlyjs='cdn')

print(f"Interactive chart saved to: {output_html_file}")


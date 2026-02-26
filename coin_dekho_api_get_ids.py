import requests
import csv
import time

# --- Configuration ---
BASE_URL = "https://api.coingecko.com/api/v3"

# FIXED: Using the exact, official category names from the CoinGecko API.
CATEGORIES_TO_SCRAPE = ["Decentralized Finance (DeFi)", "Real World Assets (RWA)"]

OUTPUT_FILE_NAME = "coingecko_company_ids.csv" # This file will be the input for Script 2

def get_all_categories():
    """Fetches the complete list of categories from CoinGecko."""
    print("--- Step 1: Fetching all available categories... ---")
    try:
        response = requests.get(f"{BASE_URL}/coins/categories/list")
        response.raise_for_status()
        print("SUCCESS! Category list fetched.")
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"ERROR: Could not fetch category list. Details: {e}")
        return None

def get_coin_ids_in_category(category_id):
    """Fetches only the IDs of all coins in a category."""
    if not category_id:
        return []
    
    all_coins = []
    page = 1
    print(f"--- Fetching company IDs for category: {category_id}... ---")
    while True:
        print(f"  > Fetching page {page}...")
        params = {'vs_currency': 'usd', 'category': category_id, 'per_page': 250, 'page': page}
        try:
            response = requests.get(f"{BASE_URL}/coins/markets", params=params)
            response.raise_for_status()
            coins_on_page = response.json()
            if not coins_on_page:
                break
            all_coins.extend(coins_on_page)
            page += 1
            time.sleep(1.5)
        except requests.exceptions.RequestException as e:
            print(f"ERROR fetching page {page}. Details: {e}")
            break
    print(f"SUCCESS! Found {len(all_coins)} companies in this category.")
    return [coin['id'] for coin in all_coins] # Return only the list of IDs

# --- Main Execution ---
if __name__ == "__main__":
    categories = get_all_categories()
    if categories:
        category_map = {cat['name']: cat['category_id'] for cat in categories}
        all_ids = set() # Use a set to automatically handle duplicates
        
        for category_name in CATEGORIES_TO_SCRAPE:
            category_id = category_map.get(category_name)
            if not category_id:
                print(f"\nWARNING: Category '{category_name}' could not be found. Please check for the exact name on CoinGecko's website.")
                continue
            
            ids = get_coin_ids_in_category(category_id)
            all_ids.update(ids)
        
        print(f"\n--- Found a total of {len(all_ids)} unique company IDs. Saving to {OUTPUT_FILE_NAME}... ---")
        with open(OUTPUT_FILE_NAME, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(['id']) # Header row
            for company_id in all_ids:
                writer.writerow([company_id])
        
        print("\nSUCCESS! Part 1 is complete. You can now run Script 2 to get the details.")

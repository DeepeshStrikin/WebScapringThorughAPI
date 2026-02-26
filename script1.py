import requests
import csv
import time # FIXED: Import the time library to add pauses

# --- Configuration ---
API_KEY = "x9OLRuiPRSaLJpbCC5OKrarfJwxHAybl3812HdzN"
HEADERS = {"X-API-KEY": API_KEY}
BASE_URL = "https://apis.dappradar.com/v2"
CATEGORY_TO_SEARCH_IN = "defi"
PAGES_TO_FETCH = 50
RWA_KEYWORDS = ["rwa", "real world asset", "tokenization", "tokenize", "securitization"]
OUTPUT_FILE_NAME = "companies_to_process.csv"

# --- Main Execution ---
if __name__ == "__main__":
    print("--- SCRIPT 1: FETCHING ALL DEFI & RWA COMPANIES FROM DAPPRADAR (IMPROVED VERSION) ---")
    
    all_dapps_from_api = []
    print(f"\n--- Fetching data from category: '{CATEGORY_TO_SEARCH_IN}' ---")
    endpoint = f"{BASE_URL}/dapps"

    for page_num in range(1, PAGES_TO_FETCH + 1):
        print(f"Requesting Page {page_num}/{PAGES_TO_FETCH}...", end="")
        params = {'page': page_num, 'resultsPerPage': 50, 'category': CATEGORY_TO_SEARCH_IN}
        try:
            response = requests.get(endpoint, headers=HEADERS, params=params)
            response.raise_for_status()
            data = response.json()
            if 'results' in data and data['results']:
                dapps = data['results']
                print(f" Success! Found {len(dapps)} dapps.")
                all_dapps_from_api.extend(dapps)
            else:
                print(" No more results.")
                break
        except requests.exceptions.RequestException as e:
            print(f" FAILED! Error: {e}")
            break
        
        # FIXED: Wait for 1 second between each API call to avoid being rate-limited.
        time.sleep(1)

    print(f"\nFetched a total of {len(all_dapps_from_api)} dapps. Now creating the final list...")

    final_company_list = []
    processed_names = set()

    for dapp in all_dapps_from_api:
        name = dapp.get('name')
        if not name or name in processed_names:
            continue

        # FIXED: Safely handle cases where description is missing (None).
        description_text = dapp.get('description')
        description_lower = description_text.lower() if description_text else ""
        
        is_rwa = False
        for keyword in RWA_KEYWORDS:
            if keyword in name.lower() or keyword in description_lower:
                is_rwa = True
                break
        
        final_company_list.append({
            "name": name,
            "category": "rwa" if is_rwa else "defi",
            "website": dapp.get('website'),
            "description": description_text # Store the original description
        })
        processed_names.add(name)

    print(f"\n--- Total unique companies to process: {len(final_company_list)}. Writing them to {OUTPUT_FILE_NAME} ---")
    
    if final_company_list:
        with open(OUTPUT_FILE_NAME, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['name', 'category', 'website', 'description']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(final_company_list)
        print("\nSUCCESS! Part 1 is complete.")
        print("Your next step is to run 'script_2_find_linkedin.py'")
    else:
        print("No companies were fetched.")
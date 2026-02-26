import requests
import csv
import time
from googlesearch import search

# --- Configuration ---
API_KEY = "QOwoWuSw5W3J4T46HsN0PdHVnovtBoI0Nko2fGa0"
HEADERS = {"X-API-KEY": API_KEY}
BASE_URL = "https://apis.dappradar.com/v2"

# CORRECTED: Using the real category names from the API test
CATEGORIES_TO_SCRAPE = ["defi", "marketplaces"] 
JOB_TITLES_TO_FIND = ["CEO", "CTO"]

# We'll split the 100 calls: 30 for each category to be safe
PAGES_PER_CATEGORY = 30 
OUTPUT_FILE_NAME = "dappradar_leads.csv"

# --- Functions ---
def get_dapp_data(category, pages):
    all_dapps = []
    print(f"\n--- Starting to fetch data for category: '{category}' ---")
    
    endpoint = f"{BASE_URL}/dapps"

    for page_num in range(1, pages + 1):
        print(f"Requesting Page {page_num}/{pages}...", end="")
        params = {
            'page': page_num,
            'resultsPerPage': 50,
            'category': category
        }
        try:
            response = requests.get(endpoint, headers=HEADERS, params=params)
            response.raise_for_status()
            data = response.json()

            if 'results' in data and data['results']:
                dapps = data['results']
                print(f" Success! Found {len(dapps)} dapps.")
                all_dapps.extend(dapps)
            else:
                print(" No more results found. Stopping for this category.")
                break
        except requests.exceptions.RequestException as e:
            print(f" FAILED! Error fetching page: {e}")
            break
        time.sleep(1)
    return all_dapps

def find_linkedin_url(company_name, title):
    query = f'"{company_name}" {title} site:linkedin.com/in/'
    print(f"  > Searching Google for: {query}")
    try:
        for url in search(query, num_results=1, lang="en"):
            if "linkedin.com/in/" in url:
                return url
        return None
    except Exception as e:
        print(f"    ! An error occurred during Google search: {e}")
        return "Search Error"
    finally:
        time.sleep(2)

# --- Main Execution ---
if __name__ == "__main__":
    print("Script started. Preparing to fetch data from DappRadar.")
    final_results = []
    
    # 1. Fetch data
    for category in CATEGORIES_TO_SCRAPE:
        dapps_list = get_dapp_data(category, PAGES_PER_CATEGORY)
        for dapp in dapps_list:
            final_results.append({
                "name": dapp.get('name'), "category": dapp.get('category', category),
                "website": dapp.get('website'), "description": dapp.get('description')
            })
    
    print(f"\n--- Total companies fetched: {len(final_results)}. Starting LinkedIn search. ---")
    
    # 2. Find LinkedIn URLs
    processed_companies = []
    if final_results:
        for i, company in enumerate(final_results):
            # To prevent errors with unnamed companies
            if not company['name']:
                print(f"\nSkipping company {i+1}/{len(final_results)} because it has no name.")
                continue

            print(f"\nProcessing company {i+1}/{len(final_results)}: {company['name']}")
            
            linkedin_found = False
            for title in JOB_TITLES_TO_FIND:
                url = find_linkedin_url(company['name'], title)
                if url:
                    company['decision_maker_title'] = title
                    company['linkedin_url'] = url
                    print(f"    > Found URL: {url}")
                    linkedin_found = True
                    break
            
            if not linkedin_found:
                company['decision_maker_title'] = "Not Found"
                company['linkedin_url'] = "Not Found"
                print("    > Could not find a LinkedIn URL.")
            processed_companies.append(company)

    # 3. Save to CSV
    print(f"\n--- Writing all data to {OUTPUT_FILE_NAME} ---")
    if processed_companies:
        with open(OUTPUT_FILE_NAME, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['name', 'category', 'website', 'description', 'decision_maker_title', 'linkedin_url']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(processed_companies)
        print("\nSUCCESS! Script finished. Your file is ready.")
    else:
        print("\nWarning: No data was fetched, so no CSV file was created.")
import requests
import csv
import time

# --- Configuration ---
BASE_URL = "https://api.coingecko.com/api/v3"
INPUT_FILE = "coingecko_company_ids.csv"
OUTPUT_FILE = "coingecko_leads_final.csv"

def get_coin_details(coin_id):
    """Fetches detailed information for a single coin ID with robust error handling."""
    print(f"  > Getting details for ID: {coin_id}...")
    try:
        params = {'localization': 'false', 'tickers': 'false', 'market_data': 'true', 'community_data': 'false', 'developer_data': 'false'}
        response = requests.get(f"{BASE_URL}/coins/{coin_id}", params=params)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError as e:
        # FIXED: Intelligent rate limit handling.
        if e.response.status_code == 429:
            print(f"    ! HIT RATE LIMIT for {coin_id}. Waiting for 60 seconds...")
            time.sleep(60)
            # IMPORTANT: We return a special status to tell the main loop to retry this same ID.
            return "RETRY" 
        else:
            print(f"    ! An HTTP error occurred for {coin_id}: {e}")
            return None # For other errors, we skip.
    except requests.exceptions.RequestException as e:
        print(f"    ! A network error occurred for {coin_id}: {e}")
        return None

# --- Main Execution ---
if __name__ == "__main__":
    print("--- SCRIPT 2: FETCHING DETAILED COMPANY DATA (FINAL, ROBUST VERSION) ---")
    
    with open(INPUT_FILE, 'r') as f:
        reader = csv.reader(f)
        next(reader)
        ids_to_process = [row[0] for row in reader]

    processed_ids = set()
    try:
        with open(OUTPUT_FILE, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                processed_ids.add(row['id'])
        print(f"Found {len(processed_ids)} companies already processed. Resuming from where we left off.")
    except FileNotFoundError:
        with open(OUTPUT_FILE, 'w', newline='', encoding='utf-8') as f:
            fieldnames = ['id', 'name', 'symbol', 'website', 'current_price', 'market_cap']
            csv.DictWriter(f, fieldnames=fieldnames).writeheader()
        print("Starting a new data collection. Output file created.")

    # Use a while loop to control the index, allowing us to retry failed requests.
    current_index = 0
    while current_index < len(ids_to_process):
        coin_id = ids_to_process[current_index]

        if coin_id in processed_ids:
            current_index += 1 # Move to the next ID if we've already done this one.
            continue

        print(f"\nProcessing company {len(processed_ids) + 1}/{len(ids_to_process)}...")
        
        details = get_coin_details(coin_id)
        
        # If we hit a rate limit, the function returns "RETRY".
        # We don't increment the index, so the loop will try the same coin_id again.
        if details == "RETRY":
            print(f"    > Retrying ID: {coin_id} after cooldown.")
            continue

        # If there was another error, we skip this ID for now.
        if not details:
            print(f"    ! Skipping ID {coin_id} due to a non-retryable error.")
            current_index += 1
            continue

        # FIXED: This block now safely handles missing websites to prevent crashes.
        homepage_links = details.get('links', {}).get('homepage', [])
        # Only take the first link if the list is not empty, otherwise, provide a default value.
        website = homepage_links[0] if homepage_links else "Not Available"

        price = details.get('market_data', {}).get('current_price', {}).get('usd', 0)
        market_cap = details.get('market_data', {}).get('market_cap', {}).get('usd', 0)

        lead_data = {
            'id': details.get('id'),
            'name': details.get('name'),
            'symbol': details.get('symbol'),
            'website': website,
            'current_price': price,
            'market_cap': market_cap,
        }
        
        # Append the new data to the final CSV file.
        with open(OUTPUT_FILE, 'a', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=lead_data.keys())
            writer.writerow(lead_data)
        
        processed_ids.add(coin_id)
        current_index += 1 # Move to the next company in the list.
        
        # A slow, steady pace is key to avoiding rate limits.
        time.sleep(3) 

    print(f"\n\nSUCCESS! All companies have been processed.")
    print(f"Your final lead generation file is ready: {OUTPUT_FILE}")
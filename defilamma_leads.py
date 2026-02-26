import requests
import csv

# --- Configuration ---
BASE_URL = "https://api.llama.fi"
OUTPUT_FILE_NAME = "defillama_leads_final.csv"

def get_all_protocols():
    """Fetches the complete list of all protocols from DeFiLlama."""
    print("--- Fetching the complete list of all protocols (this is the only API call needed)... ---")
    try:
        response = requests.get(f"{BASE_URL}/protocols")
        response.raise_for_status()
        protocols = response.json()
        print(f"SUCCESS! Found {len(protocols)} total protocols.")
        return protocols
    except requests.exceptions.RequestException as e:
        print(f"ERROR: Could not fetch the protocol list. Details: {e}")
        return None

# --- Main Execution ---
if __name__ == "__main__":
    all_protocol_list = get_all_protocols()
    
    if all_protocol_list is None:
        print("Aborting, as the main data could not be fetched.")
    else:
        # Instead of calling a separate RWA endpoint, we will now filter the main list.
        print("--- Filtering the master list to identify DeFi and RWA protocols... ---")
        
        all_leads = []
        for protocol in all_protocol_list:
            # The category is a field inside each protocol's data.
            protocol_category = protocol.get('category')
            
            # We check if the category is 'RWA'. If so, we label it.
            # Otherwise, it's considered part of the broader 'DeFi' space.
            # We will exclude protocols with no category.
            
            if protocol_category == "RWA":
                category_label = "RWA"
            elif protocol_category is not None:
                # Any other protocol with a defined category is part of the DeFi ecosystem.
                category_label = "DeFi"
            else:
                # Skip protocols that have no category (e.g., Chains, Games, CEXs).
                continue

            lead_data = {
                'name': protocol.get('name'),
                'symbol': protocol.get('symbol'),
                'category': category_label,
                'tvl': protocol.get('tvl'),
                'website_url': protocol.get('url'),
                'twitter': protocol.get('twitter'),
                'defillama_slug': protocol.get('slug')
            }
            all_leads.append(lead_data)
        
        print(f"\n--- Processing complete. Found {len(all_leads)} relevant DeFi & RWA protocols. ---")

        # Save all the collected data to a single CSV file.
        with open(OUTPUT_FILE_NAME, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['name', 'symbol', 'category', 'tvl', 'website_url', 'twitter', 'defillama_slug']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(all_leads)
        
        print(f"SUCCESS! All data has been saved to '{OUTPUT_FILE_NAME}'")
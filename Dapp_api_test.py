import requests

# --- Configuration ---
API_KEY = "x9OLRuiPRSaLJpbCC5OKrarfJwxHAybl3812HdzN" 
HEADERS = {"X-API-KEY": API_KEY}
BASE_URL = "https://apis.dappradar.com/v2"

# --- Main Test ---
print("--- FINAL API STRUCTURE TEST ---")

# --- Test 1: Calling the general /dapps endpoint WITHOUT a category filter ---
print("\n--- Test 1: Calling general '/dapps' endpoint ---")
try:
    response = requests.get(f"{BASE_URL}/dapps", headers=HEADERS, params={'resultsPerPage': 5})
    response.raise_for_status()
    data = response.json()
    print("SUCCESS! The general '/dapps' endpoint works.")
    print("Sample Dapps (mixed categories):")
    for dapp in data.get('results', []):
        print(f"  - {dapp.get('name')} (Category: {dapp.get('category')})")
except requests.exceptions.RequestException as e:
    print(f"FAILED. Error: {e}")

# --- Test 2: Calling the SPECIFIC /defi/dapps endpoint ---
print("\n--- Test 2: Calling specific '/defi/dapps' endpoint ---")
try:
    response = requests.get(f"{BASE_URL}/defi/dapps", headers=HEADERS, params={'resultsPerPage': 5})
    response.raise_for_status()
    data = response.json()
    print("SUCCESS! The specific '/defi/dapps' endpoint works.")
    print("Sample Dapps (DeFi only):")
    for dapp in data.get('results', []):
        print(f"  - {dapp.get('name')}")
except requests.exceptions.RequestException as e:
    print(f"FAILED. Error: {e}")
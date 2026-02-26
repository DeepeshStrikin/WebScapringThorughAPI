import requests

url = "https://app.rwa.xyz/graphql"
headers = {
    "Content-Type": "application/json",
    "Referer": "https://app.rwa.xyz/platform-overview",
    "User-Agent": "Mozilla/5.0"
}

query = {
    "query": """
    {
      platforms {
        name
        website
        category
        tvl
        apy
      }
    }
    """
}

response = requests.post(url, json=query, headers=headers)

print("Status Code:", response.status_code)
print("Response Text (first 500 chars):", response.text[:500])  # 👀 see what the server actually returned

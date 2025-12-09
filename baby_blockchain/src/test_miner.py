import requests

# The URL of your node
url = "http://127.0.0.1:5001/mine_block"

print("⛏️  Requesting to mine a block...")

# Send the POST request
response = requests.post(url)

# Print the result
print(response.json())
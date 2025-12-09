import requests

# 1. The Target: We are talking TO Node 5000
url = "http://127.0.0.1:5000/nodes/register"

# 2. The Payload: We are telling it about Node 5001
# The structure must match what your Flask app expects: { "nodes": [...] }
payload = {
    "nodes": ["http://127.0.0.1:5001"]
}

print(f"📡 Connecting Node 5000 to neighbors: {payload['nodes']}...")

try:
    # 3. Send the POST request
    # 'json=payload' automatically handles the headers and formatting
    response = requests.post(url, json=payload)
    
    # 4. Check results
    if response.status_code == 201:
        print("✅ Success! Node 5000 now knows about Node 5001.")
        print("Server Response:", response.json())
    else:
        print(f"❌ Failed (Code {response.status_code})")
        print(response.text)

except Exception as e:
    print(f"Error: Could not connect to Node 5000. Is it running? \n{e}")
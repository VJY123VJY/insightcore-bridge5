import requests
import json
import hmac
import hashlib

# Load the demo request
with open('demo_requests/accept.json', 'r') as f:
    packet = json.load(f)

# The SECRET (should match the one in config)
SECRET = b'shared-secret'

# Create the signature
payload = json.dumps(packet, separators=(',', ':'))
signature = hmac.new(SECRET, payload.encode(), hashlib.sha256).hexdigest()

# Send the request
url = 'http://127.0.0.1:8001/ingest'
headers = {'x-signature': signature, 'Content-Type': 'application/json'}

response = requests.post(url, data=payload, headers=headers)
print(f"Status Code: {response.status_code}")
print(f"Response: {response.json()}")
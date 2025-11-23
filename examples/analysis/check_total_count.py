"""
Quick script to get the total container count from SOAR API.
"""

import os
from dotenv import load_dotenv
from src.splunk_soar.client import SoarClient

load_dotenv()

client = SoarClient(
    url=os.getenv('SOAR_URL'),
    token=os.getenv('SOAR_TOKEN'),
    verify=os.getenv('SOAR_VERIFY_SSL', 'false').lower() == 'true',
    read_only=True
)

print("Fetching container count...")

# Get first page to see total count
response = client.containers.list(page=0, page_size=1)

if response and 'count' in response:
    total_count = response['count']
    print(f"\nTotal containers in SOAR instance: {total_count:,}")
    print(f"Data returned: {len(response.get('data', []))} containers")
else:
    print(f"Response: {response}")

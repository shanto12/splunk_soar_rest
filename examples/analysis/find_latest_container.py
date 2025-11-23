"""
Find the container with the highest ID (most recently created) in SOAR instance.
Uses read operations only.
"""

import os
from dotenv import load_dotenv
from src.splunk_soar.client import SoarClient

# Load environment variables
load_dotenv()

# Initialize SOAR client in read-only mode
client = SoarClient(
    url=os.getenv('SOAR_URL'),
    token=os.getenv('SOAR_TOKEN'),
    verify=os.getenv('SOAR_VERIFY_SSL', 'false').lower() == 'true',
    read_only=True  # Ensure read-only mode
)

print("Fetching containers to find the one with highest ID...")

# List containers with sorting by ID descending to get the latest first
# SOAR API supports sorting with _sort parameter
result = client.containers.list(
    page_size=1,  # We only need the first one
    sort='-id'    # Sort by ID descending (highest first)
)

if isinstance(result, dict):
    total_count = result.get('count', 0)
    containers = result.get('data', [])
    
    print(f"\n{'='*70}")
    print(f"LATEST CONTAINER (HIGHEST ID)")
    print(f"{'='*70}")
    print(f"Total containers in system: {total_count}")
    
    if containers:
        latest = containers[0]
        print(f"\nHighest Container ID: {latest.get('id')}")
        print(f"Name: {latest.get('name')}")
        print(f"Label: {latest.get('label')}")
        print(f"Status: {latest.get('status')}")
        print(f"Severity: {latest.get('severity')}")
        print(f"Created: {latest.get('create_time')}")
        print(f"Modified: {latest.get('modified_time')}")
        print(f"Owner: {latest.get('owner_name', 'N/A')}")
        print(f"{'='*70}")
        
        # Save to file
        with open('latest_container.txt', 'w') as f:
            f.write(f"LATEST CONTAINER (HIGHEST ID)\n")
            f.write(f"{'='*70}\n")
            f.write(f"Total containers in system: {total_count}\n\n")
            f.write(f"Highest Container ID: {latest.get('id')}\n")
            f.write(f"Name: {latest.get('name')}\n")
            f.write(f"Label: {latest.get('label')}\n")
            f.write(f"Status: {latest.get('status')}\n")
            f.write(f"Severity: {latest.get('severity')}\n")
            f.write(f"Created: {latest.get('create_time')}\n")
            f.write(f"Modified: {latest.get('modified_time')}\n")
            f.write(f"Owner: {latest.get('owner_name', 'N/A')}\n")
        
        print("\nResults saved to: latest_container.txt")
    else:
        print("No containers found!")
else:
    print("Unexpected response format:", result)

"""
Simple script to count total containers in SOAR instance using read operations only.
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

# List all containers
print("Fetching all containers from SOAR instance...")
result = client.containers.list()

# Prepare output
output_lines = []

# Extract count
if isinstance(result, dict):
    total_count = result.get('count', 0)
    num_data = len(result.get('data', []))
    
    output_lines.append(f"\n{'='*60}")
    output_lines.append(f"SOAR INSTANCE CONTAINER COUNT")
    output_lines.append(f"{'='*60}")
    output_lines.append(f"Total containers: {total_count}")
    output_lines.append(f"Containers in current page: {num_data}")
    output_lines.append(f"{'='*60}")
    
    # Show some details about the containers
    if num_data > 0:
        output_lines.append(f"\nShowing first {min(5, num_data)} containers:")
        for i, container in enumerate(result['data'][:5], 1):
            output_lines.append(f"\n{i}. ID: {container.get('id')}")
            output_lines.append(f"   Name: {container.get('name')}")
            output_lines.append(f"   Label: {container.get('label')}")
            output_lines.append(f"   Status: {container.get('status')}")
            output_lines.append(f"   Severity: {container.get('severity')}")
            output_lines.append(f"   Created: {container.get('create_time')}")
else:
    output_lines.append("Unexpected response format: " + str(result))

# Print to console
for line in output_lines:
    print(line)

# Save to file
with open('container_count_result.txt', 'w') as f:
    f.write('\n'.join(output_lines))
    
print("\n\nResults saved to: container_count_result.txt")

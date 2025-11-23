"""
Get container IDs for specific labels: events, es_soar_integration, findings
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
    read_only=True
)

# Labels to search for
target_labels = ['events', 'es_soar_integration', 'findings']

print("Searching for containers with the following labels:")
for label in target_labels:
    print(f"  - {label}")
print()

# Dictionary to store containers by label
containers_by_label = {label: [] for label in target_labels}

# Search for each label
for label in target_labels:
    print(f"Fetching containers with label '{label}'...")
    
    try:
        # Use the list_by_label method which filters by label
        result = client.containers.list_by_label(label, page_size=1000)
        
        if isinstance(result, dict):
            containers = result.get('data', [])
            count = result.get('count', 0)
            
            print(f"  Found {count} containers with label '{label}'")
            
            for container in containers:
                containers_by_label[label].append({
                    'id': container.get('id'),
                    'name': container.get('name'),
                    'status': container.get('status'),
                    'severity': container.get('severity'),
                    'created': container.get('create_time')
                })
    except Exception as e:
        print(f"  Error fetching containers for label '{label}': {e}")

print(f"\n{'='*80}")
print("CONTAINER IDs BY LABEL")
print(f"{'='*80}\n")

output_lines = []
output_lines.append("CONTAINER IDs BY LABEL")
output_lines.append("="*80)
output_lines.append("")

# Display results for each label
for label in target_labels:
    containers = containers_by_label[label]
    count = len(containers)
    
    print(f"Label: '{label}' - {count} containers")
    print("-" * 80)
    output_lines.append(f"Label: '{label}' - {count} containers")
    output_lines.append("-" * 80)
    
    if containers:
        # Show all container IDs
        print(f"Container IDs: {', '.join([str(c['id']) for c in containers])}")
        output_lines.append(f"Container IDs: {', '.join([str(c['id']) for c in containers])}")
        output_lines.append("")
        
        # Show detailed information
        print("\nDetailed Information:")
        output_lines.append("Detailed Information:")
        
        for i, container in enumerate(containers, 1):
            info = f"{i}. ID: {container['id']}"
            print(info)
            output_lines.append(info)
            
            info = f"   Name: {container['name'][:100]}"
            print(info)
            output_lines.append(info)
            
            info = f"   Status: {container['status']}, Severity: {container['severity']}"
            print(info)
            output_lines.append(info)
            
            info = f"   Created: {container['created']}"
            print(info)
            output_lines.append(info)
            output_lines.append("")
    else:
        msg = "No containers found with this label"
        print(msg)
        output_lines.append(msg)
    
    print()
    output_lines.append("")

# Summary
print(f"{'='*80}")
print("SUMMARY")
print(f"{'='*80}")
output_lines.append("="*80)
output_lines.append("SUMMARY")
output_lines.append("="*80)

total = sum(len(containers_by_label[label]) for label in target_labels)
print(f"Total containers across all specified labels: {total}")
output_lines.append(f"Total containers across all specified labels: {total}")

for label in target_labels:
    count = len(containers_by_label[label])
    info = f"  {label}: {count} containers"
    print(info)
    output_lines.append(info)

# Save to file
with open('containers_by_specific_labels.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(output_lines))

print(f"\n{'='*80}")
print("Results saved to: containers_by_specific_labels.txt")
print(f"{'='*80}")

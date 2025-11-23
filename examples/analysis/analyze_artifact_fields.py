"""
Analyze containers created in the last 3 days based on artifact field population.
Checks for 'account_owner' and 'email_contact' fields.
Uses read operations only.
"""

import os
from datetime import datetime, timedelta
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

print("Analyzing containers created in the last 3 days...")
print("Checking for 'account_owner' and 'email_contact' fields in artifacts\n")

# Calculate date 3 days ago
three_days_ago = datetime.utcnow() - timedelta(days=3)
three_days_ago_str = three_days_ago.strftime('%Y-%m-%dT%H:%M:%S.%fZ')

print(f"Searching from: {three_days_ago_str}")
print(f"Current time (UTC): {datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%S.%fZ')}\n")

# Get containers created in the last 3 days
containers_result = client.containers.list(
    _filter_create_time__gte=f'"{three_days_ago_str}"',
    page_size=500,  # Get more containers
    sort='-id'
)

# Categories for containers
both_populated = []
only_email = []
only_account = []
neither_populated = []

total_containers = 0
containers_with_artifacts = 0

if isinstance(containers_result, dict):
    containers = containers_result.get('data', [])
    total_containers = len(containers)
    
    print(f"Found {total_containers} containers created in the last 3 days")
    print("Analyzing artifacts...\n")
    
    for idx, container in enumerate(containers, 1):
        container_id = container.get('id')
        container_name = container.get('name')
        
        if idx % 50 == 0:
            print(f"Progress: {idx}/{total_containers} containers analyzed...")
        
        try:
            # Get artifacts for this container
            artifacts_result = client.artifacts.list(_filter_container=container_id)
            
            if isinstance(artifacts_result, dict):
                artifacts = artifacts_result.get('data', [])
                
                if not artifacts:
                    # No artifacts, count as neither populated
                    neither_populated.append({
                        'container_id': container_id,
                        'container_name': container_name,
                        'created': container.get('create_time'),
                        'reason': 'No artifacts'
                    })
                    continue
                
                containers_with_artifacts += 1
                
                # Check all artifacts for these fields
                has_account_owner = False
                has_email_contact = False
                
                for artifact in artifacts:
                    cef = artifact.get('cef', {})
                    
                    # Check for account_owner field (case insensitive)
                    for key in cef.keys():
                        if key.lower() == 'account_owner' or key.lower() == 'accountowner':
                            value = cef[key]
                            if value and str(value).strip():  # Check if populated
                                has_account_owner = True
                        
                        if key.lower() == 'email_contact' or key.lower() == 'emailcontact':
                            value = cef[key]
                            if value and str(value).strip():  # Check if populated
                                has_email_contact = True
                    
                    # If both found, no need to check more artifacts
                    if has_account_owner and has_email_contact:
                        break
                
                # Categorize the container
                container_info = {
                    'container_id': container_id,
                    'container_name': container_name[:80],
                    'created': container.get('create_time'),
                    'label': container.get('label'),
                    'num_artifacts': len(artifacts)
                }
                
                if has_account_owner and has_email_contact:
                    both_populated.append(container_info)
                elif has_email_contact and not has_account_owner:
                    only_email.append(container_info)
                elif has_account_owner and not has_email_contact:
                    only_account.append(container_info)
                else:
                    neither_populated.append(container_info)
                    
        except Exception as e:
            print(f"Error checking container {container_id}: {e}")
            continue

# Display results
print(f"\n{'='*80}")
print(f"ANALYSIS RESULTS - LAST 3 DAYS")
print(f"{'='*80}\n")

output_lines = []
output_lines.append("ARTIFACT FIELD ANALYSIS - LAST 3 DAYS")
output_lines.append("="*80)
output_lines.append(f"Analysis period: Last 3 days (from {three_days_ago_str})")
output_lines.append(f"Total containers found: {total_containers}")
output_lines.append(f"Containers with artifacts: {containers_with_artifacts}")
output_lines.append("="*80)
output_lines.append("")

# Summary counts
print("SUMMARY COUNTS:")
print(f"  Total containers (last 3 days): {total_containers}")
print(f"  Containers with artifacts: {containers_with_artifacts}")
print()

output_lines.append("SUMMARY COUNTS:")
output_lines.append(f"  Total containers (last 3 days): {total_containers}")
output_lines.append(f"  Containers with artifacts: {containers_with_artifacts}")
output_lines.append("")

# Four categories
categories = [
    ("Both 'email_contact' AND 'account_owner' populated", both_populated),
    ("Only 'email_contact' populated (account_owner missing)", only_email),
    ("Only 'account_owner' populated (email_contact missing)", only_account),
    ("Neither field populated", neither_populated)
]

for category_name, category_list in categories:
    count = len(category_list)
    print(f"{category_name}: {count}")
    output_lines.append(f"{category_name}: {count}")

print(f"\n{'='*80}")
output_lines.append("")
output_lines.append("="*80)

# Detailed breakdown
for category_name, category_list in categories:
    count = len(category_list)
    
    print(f"\n{category_name.upper()}: {count} containers")
    print("-" * 80)
    output_lines.append("")
    output_lines.append(f"{category_name.upper()}: {count} containers")
    output_lines.append("-" * 80)
    
    if count > 0:
        # Show first 5 examples
        for i, container in enumerate(category_list[:5], 1):
            info = f"{i}. Container ID: {container['container_id']}"
            print(info)
            output_lines.append(info)
            
            info = f"   Name: {container['container_name']}"
            print(info)
            output_lines.append(info)
            
            if 'label' in container:
                info = f"   Label: {container['label']}"
                print(info)
                output_lines.append(info)
            
            if 'num_artifacts' in container:
                info = f"   Artifacts: {container['num_artifacts']}"
                print(info)
                output_lines.append(info)
            
            info = f"   Created: {container['created']}"
            print(info)
            output_lines.append(info)
            
            if 'reason' in container:
                info = f"   Reason: {container['reason']}"
                print(info)
                output_lines.append(info)
            
            output_lines.append("")
        
        if count > 5:
            msg = f"   ... and {count - 5} more containers"
            print(msg)
            output_lines.append(msg)
    else:
        msg = "   No containers in this category"
        print(msg)
        output_lines.append(msg)

# Save to file
with open('artifact_field_analysis.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(output_lines))

print(f"\n{'='*80}")
print("Results saved to: artifact_field_analysis.txt")
print(f"{'='*80}")

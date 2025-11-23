"""
Find containers with artifacts having detection_type field with values 
OTHER than 'misconfiguration'. Searching broader time range.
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

print("Searching for containers with detection_type != 'misconfiguration'...")
print("Expanding search to last 30 days...\n")

# Calculate date 30 days ago for broader search
thirty_days_ago = datetime.utcnow() - timedelta(days=30)
thirty_days_ago_str = thirty_days_ago.strftime('%Y-%m-%dT%H:%M:%S.%fZ')

print(f"Searching from: {thirty_days_ago_str}\n")

# Get containers from last 30 days
containers_result = client.containers.list(
    _filter_create_time__gte=f'"{thirty_days_ago_str}"',
    page_size=200,  # Get more containers
    sort='-id'
)

matching_containers = []
total_checked = 0
detection_type_stats = {}

if isinstance(containers_result, dict):
    containers = containers_result.get('data', [])
    total_containers = len(containers)
    
    print(f"Found {total_containers} containers in the last 30 days")
    print("Checking artifacts...\n")
    
    for container in containers:
        container_id = container.get('id')
        total_checked += 1
        
        if total_checked % 20 == 0:
            print(f"Checked {total_checked}/{total_containers} containers... Found {len(matching_containers)} matches so far")
        
        try:
            artifacts_result = client.artifacts.list(_filter_container=container_id)
            
            if isinstance(artifacts_result, dict):
                artifacts = artifacts_result.get('data', [])
                
                for artifact in artifacts:
                    cef = artifact.get('cef', {})
                    
                    # Look for detection_type field (case insensitive)
                    detection_type = None
                    detection_field = None
                    
                    for key in cef.keys():
                        if key.lower() in ['detection_type', 'detectiontype']:
                            detection_type = cef[key]
                            detection_field = key
                            break
                    
                    if detection_type:
                        # Track statistics
                        if detection_type not in detection_type_stats:
                            detection_type_stats[detection_type] = 0
                        detection_type_stats[detection_type] += 1
                        
                        # Check if NOT misconfiguration
                        if detection_type.lower() != 'misconfiguration':
                            matching_containers.append({
                                'container_id': container_id,
                                'container_name': container.get('name'),
                                'container_label': container.get('label'),
                                'container_created': container.get('create_time'),
                                'container_severity': container.get('severity'),
                                'artifact_id': artifact.get('id'),
                                'artifact_name': artifact.get('name'),
                                'detection_type': detection_type,
                                'detection_field': detection_field
                            })
                            
                            # Stop checking this container
                            break
                
                # Stop if we found 5 matching containers
                if len(matching_containers) >= 5:
                    print(f"\nFound 5 matching containers! Stopping search.")
                    break
                    
        except Exception as e:
            print(f"Error checking container {container_id}: {e}")
            continue

# Display results
print(f"\n{'='*80}")
print(f"SEARCH RESULTS")
print(f"{'='*80}\n")

output_lines = []
output_lines.append("CONTAINERS WITH detection_type != 'misconfiguration'")
output_lines.append("="*80)
output_lines.append(f"Search period: Last 30 days")
output_lines.append(f"Total containers checked: {total_checked}")
output_lines.append(f"Total matching containers found: {len(matching_containers)}")
output_lines.append("="*80)
output_lines.append("")

# Show detection_type statistics
if detection_type_stats:
    print("Detection Type Statistics:")
    output_lines.append("Detection Type Statistics:")
    for dt_value, count in sorted(detection_type_stats.items(), key=lambda x: x[1], reverse=True):
        info = f"  '{dt_value}': {count} occurrences"
        print(info)
        output_lines.append(info)
    print()
    output_lines.append("")

if matching_containers:
    print(f"Found {len(matching_containers)} containers with detection_type != 'misconfiguration':\n")
    output_lines.append(f"Found {len(matching_containers)} containers:")
    output_lines.append("")
    
    for i, match in enumerate(matching_containers, 1):
        info = f"{i}. Container ID: {match['container_id']}"
        print(info)
        output_lines.append(info)
        
        info = f"   Name: {match['container_name'][:100]}"
        print(info)
        output_lines.append(info)
        
        info = f"   Label: {match['container_label']}"
        print(info)
        output_lines.append(info)
        
        info = f"   Severity: {match['container_severity']}"
        print(info)
        output_lines.append(info)
        
        info = f"   Created: {match['container_created']}"
        print(info)
        output_lines.append(info)
        
        info = f"   Artifact ID: {match['artifact_id']}"
        print(info)
        output_lines.append(info)
        
        info = f"   detection_type: '{match['detection_type']}'"
        print(info)
        output_lines.append(info)
        
        print()
        output_lines.append("")
else:
    msg = "\nNo containers found with detection_type != 'misconfiguration'"
    msg2 = "All artifacts in the searched period have detection_type = 'misconfiguration'"
    print(msg)
    print(msg2)
    output_lines.append(msg)
    output_lines.append(msg2)

# Save to file
with open('detection_type_search_results.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(output_lines))

print(f"\n{'='*80}")
print("Results saved to: detection_type_search_results.txt")
print(f"{'='*80}")

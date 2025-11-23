"""
Find containers created in the last 5 days that have artifacts with 
detection_type field set to a value OTHER than 'misconfiguration'.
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
    read_only=True  # Ensure read-only mode
)

print("Searching for containers created in the last 5 days...")
print("Looking for artifacts with detection_type != 'misconfiguration'\n")

# Calculate date 5 days ago
five_days_ago = datetime.utcnow() - timedelta(days=5)
five_days_ago_str = five_days_ago.strftime('%Y-%m-%dT%H:%M:%S.%fZ')

print(f"Searching from: {five_days_ago_str}")
print(f"Current time (UTC): {datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%S.%fZ')}\n")

# Get containers created in the last 5 days
# Using filter for create_time
containers_result = client.containers.list(
    _filter_create_time__gte=f'"{five_days_ago_str}"',
    page_size=100,  # Get more containers to search through
    sort='-id'  # Sort by newest first
)

matching_containers = []
total_checked = 0

if isinstance(containers_result, dict):
    containers = containers_result.get('data', [])
    total_containers = len(containers)
    
    print(f"Found {total_containers} containers created in the last 5 days")
    print("Checking artifacts for each container...\n")
    
    for container in containers:
        container_id = container.get('id')
        total_checked += 1
        
        # Get artifacts for this container
        try:
            artifacts_result = client.artifacts.list(_filter_container=container_id)
            
            if isinstance(artifacts_result, dict):
                artifacts = artifacts_result.get('data', [])
                
                # Check each artifact for detection_type field
                for artifact in artifacts:
                    cef = artifact.get('cef', {})
                    
                    # Check if detection_type exists and is NOT 'misconfiguration'
                    if 'detection_type' in cef or 'detectionType' in cef:
                        detection_type = cef.get('detection_type') or cef.get('detectionType')
                        
                        if detection_type and detection_type.lower() != 'misconfiguration':
                            matching_containers.append({
                                'container_id': container_id,
                                'container_name': container.get('name'),
                                'container_label': container.get('label'),
                                'container_created': container.get('create_time'),
                                'artifact_id': artifact.get('id'),
                                'artifact_name': artifact.get('name'),
                                'detection_type': detection_type,
                                'cef_data': cef
                            })
                            
                            # Stop checking this container once we find a match
                            break
                
                # Stop if we found 5 matching containers
                if len(matching_containers) >= 5:
                    break
                    
        except Exception as e:
            print(f"Error checking container {container_id}: {e}")
            continue

# Display results
print(f"\n{'='*80}")
print(f"RESULTS: Found {len(matching_containers)} matching containers (checked {total_checked} containers)")
print(f"{'='*80}\n")

output_lines = []
output_lines.append(f"CONTAINERS WITH detection_type != 'misconfiguration'")
output_lines.append(f"{'='*80}")
output_lines.append(f"Search criteria: Containers created in last 5 days")
output_lines.append(f"Total matching containers found: {len(matching_containers)}")
output_lines.append(f"Total containers checked: {total_checked}")
output_lines.append(f"{'='*80}\n")

if matching_containers:
    for i, match in enumerate(matching_containers, 1):
        info = f"\n{i}. Container ID: {match['container_id']}"
        print(info)
        output_lines.append(info)
        
        info = f"   Container Name: {match['container_name']}"
        print(info)
        output_lines.append(info)
        
        info = f"   Label: {match['container_label']}"
        print(info)
        output_lines.append(info)
        
        info = f"   Created: {match['container_created']}"
        print(info)
        output_lines.append(info)
        
        info = f"   Artifact ID: {match['artifact_id']}"
        print(info)
        output_lines.append(info)
        
        info = f"   Artifact Name: {match['artifact_name']}"
        print(info)
        output_lines.append(info)
        
        info = f"   detection_type: {match['detection_type']}"
        print(info)
        output_lines.append(info)
        
        # Show some additional CEF fields for context
        cef = match['cef_data']
        if len(cef) > 1:  # If there are other fields besides detection_type
            info = f"   Other CEF fields: {', '.join([k for k in cef.keys() if k not in ['detection_type', 'detectionType']][:5])}"
            print(info)
            output_lines.append(info)
else:
    msg = "No matching containers found!"
    print(msg)
    output_lines.append(msg)

# Save to file
with open('detection_type_results.txt', 'w') as f:
    f.write('\n'.join(output_lines))

print(f"\n{'='*80}")
print("Results saved to: detection_type_results.txt")
print(f"{'='*80}")

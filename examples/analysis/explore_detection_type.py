"""
Explore artifacts in recent containers to find detection_type field variations.
Uses read operations only.
"""

import os
from datetime import datetime, timedelta
from dotenv import load_dotenv
from src.splunk_soar.client import SoarClient
import json

# Load environment variables
load_dotenv()

# Initialize SOAR client in read-only mode
client = SoarClient(
    url=os.getenv('SOAR_URL'),
    token=os.getenv('SOAR_TOKEN'),
    verify=os.getenv('SOAR_VERIFY_SSL', 'false').lower() == 'true',
    read_only=True
)

print("Exploring artifacts in recent containers to find detection_type field...\n")

# Calculate date 5 days ago
five_days_ago = datetime.utcnow() - timedelta(days=5)
five_days_ago_str = five_days_ago.strftime('%Y-%m-%dT%H:%M:%S.%fZ')

print(f"Searching from: {five_days_ago_str}\n")

# Get recent containers
containers_result = client.containers.list(
    _filter_create_time__gte=f'"{five_days_ago_str}"',
    page_size=50,
    sort='-id'
)

detection_type_values = {}
containers_with_detection_type = []
sample_artifacts = []

if isinstance(containers_result, dict):
    containers = containers_result.get('data', [])
    
    print(f"Checking {len(containers)} recent containers...\n")
    
    for container in containers[:20]:  # Check first 20 containers
        container_id = container.get('id')
        
        try:
            artifacts_result = client.artifacts.list(_filter_container=container_id)
            
            if isinstance(artifacts_result, dict):
                artifacts = artifacts_result.get('data', [])
                
                for artifact in artifacts:
                    cef = artifact.get('cef', {})
                    
                    # Look for detection_type in various formats
                    detection_type = None
                    detection_field = None
                    
                    for key in cef.keys():
                        if 'detection' in key.lower() and 'type' in key.lower():
                            detection_type = cef[key]
                            detection_field = key
                            break
                    
                    if detection_type:
                        # Track the value
                        if detection_type not in detection_type_values:
                            detection_type_values[detection_type] = []
                        
                        detection_type_values[detection_type].append({
                            'container_id': container_id,
                            'container_name': container.get('name'),
                            'artifact_id': artifact.get('id'),
                            'field_name': detection_field
                        })
                        
                        # Save sample
                        if len(sample_artifacts) < 10:
                            sample_artifacts.append({
                                'container_id': container_id,
                                'container_name': container.get('name')[:80],
                                'artifact_id': artifact.get('id'),
                                'artifact_name': artifact.get('name'),
                                'detection_field': detection_field,
                                'detection_type': detection_type,
                                'all_cef_fields': list(cef.keys())
                            })
                        
        except Exception as e:
            print(f"Error checking container {container_id}: {e}")
            continue

# Display results
print(f"\n{'='*80}")
print(f"DETECTION_TYPE FIELD ANALYSIS")
print(f"{'='*80}\n")

output_lines = []
output_lines.append("DETECTION_TYPE FIELD ANALYSIS")
output_lines.append("="*80)
output_lines.append("")

if detection_type_values:
    print(f"Found {len(detection_type_values)} different detection_type values:\n")
    output_lines.append(f"Found {len(detection_type_values)} different detection_type values:")
    output_lines.append("")
    
    for value, occurrences in detection_type_values.items():
        info = f"  '{value}': {len(occurrences)} occurrences"
        print(info)
        output_lines.append(info)
    
    print(f"\n{'='*80}")
    print("CONTAINERS WITH detection_type != 'misconfiguration':")
    print(f"{'='*80}\n")
    output_lines.append("")
    output_lines.append("="*80)
    output_lines.append("CONTAINERS WITH detection_type != 'misconfiguration':")
    output_lines.append("="*80)
    output_lines.append("")
    
    count = 0
    for value, occurrences in detection_type_values.items():
        if value.lower() != 'misconfiguration':
            for occurrence in occurrences[:5]:  # Limit to 5 per value
                if count >= 5:  # Total limit of 5
                    break
                count += 1
                
                info = f"{count}. Container ID: {occurrence['container_id']}"
                print(info)
                output_lines.append(info)
                
                info = f"   Container Name: {occurrence['container_name']}"
                print(info)
                output_lines.append(info)
                
                info = f"   Artifact ID: {occurrence['artifact_id']}"
                print(info)
                output_lines.append(info)
                
                info = f"   Field Name: {occurrence['field_name']}"
                print(info)
                output_lines.append(info)
                
                info = f"   detection_type Value: '{value}'"
                print(info)
                output_lines.append(info)
                output_lines.append("")
                print()
            
            if count >= 5:
                break
    
    if count == 0:
        msg = "All detection_type values are 'misconfiguration'"
        print(msg)
        output_lines.append(msg)
    
    # Show sample artifacts
    print(f"\n{'='*80}")
    print("SAMPLE ARTIFACTS WITH DETECTION_TYPE FIELD:")
    print(f"{'='*80}\n")
    output_lines.append("")
    output_lines.append("="*80)
    output_lines.append("SAMPLE ARTIFACTS:")
    output_lines.append("="*80)
    output_lines.append("")
    
    for i, sample in enumerate(sample_artifacts[:5], 1):
        print(f"{i}. Container {sample['container_id']}: {sample['container_name']}")
        print(f"   Artifact {sample['artifact_id']}: {sample['artifact_name']}")
        print(f"   Field: {sample['detection_field']} = '{sample['detection_type']}'")
        print(f"   All CEF fields: {', '.join(sample['all_cef_fields'][:10])}")
        print()
        
        output_lines.append(f"{i}. Container {sample['container_id']}: {sample['container_name']}")
        output_lines.append(f"   Artifact {sample['artifact_id']}: {sample['artifact_name']}")
        output_lines.append(f"   Field: {sample['detection_field']} = '{sample['detection_type']}'")
        output_lines.append(f"   All CEF fields: {', '.join(sample['all_cef_fields'][:10])}")
        output_lines.append("")
else:
    msg = "No artifacts with detection_type field found in recent containers."
    print(msg)
    output_lines.append(msg)

# Save to file
with open('detection_type_analysis.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(output_lines))

print(f"{'='*80}")
print("Results saved to: detection_type_analysis.txt")
print(f"{'='*80}")

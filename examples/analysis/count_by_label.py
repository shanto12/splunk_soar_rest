"""
Get total count of all containers in SOAR instance grouped by label.
Uses read operations only.
"""

import os
from dotenv import load_dotenv
from src.splunk_soar.client import SoarClient
from collections import defaultdict

# Load environment variables
load_dotenv()

# Initialize SOAR client in read-only mode
client = SoarClient(
    url=os.getenv('SOAR_URL'),
    token=os.getenv('SOAR_TOKEN'),
    verify=os.getenv('SOAR_VERIFY_SSL', 'false').lower() == 'true',
    read_only=True
)

print("Fetching all containers from SOAR instance...")
print("This may take a moment for large instances...\n")

# Dictionary to store counts by label
label_counts = defaultdict(int)
total_containers = 0
page = 0
page_size = 100

# Paginate through all containers
while True:
    try:
        # Get containers with pagination
        result = client.containers.list(
            page=page,
            page_size=page_size,
            sort='-id'
        )
        
        if isinstance(result, dict):
            containers = result.get('data', [])
            
            if not containers:
                # No more containers
                break
            
            # Count containers by label
            for container in containers:
                label = container.get('label', 'No Label')
                if not label:
                    label = 'No Label'
                label_counts[label] += 1
                total_containers += 1
            
            print(f"Processed {total_containers} containers so far...")
            
            # Check if we've reached the end
            total_count = result.get('count', 0)
            if total_containers >= total_count:
                break
            
            page += 1
        else:
            print("Unexpected response format")
            break
            
    except Exception as e:
        print(f"Error fetching containers: {e}")
        break

# Display results
print(f"\n{'='*80}")
print(f"CONTAINER COUNT BY LABEL")
print(f"{'='*80}\n")

output_lines = []
output_lines.append("CONTAINER COUNT BY LABEL")
output_lines.append("="*80)
output_lines.append(f"Total containers in SOAR instance: {total_containers}")
output_lines.append(f"Number of unique labels: {len(label_counts)}")
output_lines.append("="*80)
output_lines.append("")

print(f"Total containers in SOAR instance: {total_containers}")
print(f"Number of unique labels: {len(label_counts)}\n")

# Sort labels by count (descending)
sorted_labels = sorted(label_counts.items(), key=lambda x: x[1], reverse=True)

print("BREAKDOWN BY LABEL:")
print("-" * 80)
output_lines.append("BREAKDOWN BY LABEL:")
output_lines.append("-" * 80)

# Display in a formatted table
print(f"{'Label Name':<40} {'Count':>10} {'Percentage':>10}")
print("-" * 80)
output_lines.append(f"{'Label Name':<40} {'Count':>10} {'Percentage':>10}")
output_lines.append("-" * 80)

for label, count in sorted_labels:
    percentage = (count / total_containers * 100) if total_containers > 0 else 0
    info = f"{label:<40} {count:>10} {percentage:>9.1f}%"
    print(info)
    output_lines.append(info)

print("-" * 80)
print(f"{'TOTAL':<40} {total_containers:>10} {100.0:>9.1f}%")
output_lines.append("-" * 80)
output_lines.append(f"{'TOTAL':<40} {total_containers:>10} {100.0:>9.1f}%")

# Additional statistics
print(f"\n{'='*80}")
print("STATISTICS:")
print(f"{'='*80}")
output_lines.append("")
output_lines.append("="*80)
output_lines.append("STATISTICS:")
output_lines.append("="*80)

if sorted_labels:
    most_common_label, most_common_count = sorted_labels[0]
    info = f"Most common label: '{most_common_label}' with {most_common_count} containers"
    print(info)
    output_lines.append(info)
    
    if len(sorted_labels) > 1:
        least_common_label, least_common_count = sorted_labels[-1]
        info = f"Least common label: '{least_common_label}' with {least_common_count} containers"
        print(info)
        output_lines.append(info)
    
    avg_per_label = total_containers / len(label_counts)
    info = f"Average containers per label: {avg_per_label:.1f}"
    print(info)
    output_lines.append(info)

# Save to file
with open('containers_by_label.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(output_lines))

print(f"\n{'='*80}")
print("Results saved to: containers_by_label.txt")
print(f"{'='*80}")

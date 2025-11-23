"""
Comprehensive analysis of all containers in Splunk SOAR instance.
Provides statistics on assignments, statuses, labels, severities, and more.
"""

import os
from datetime import datetime
from collections import defaultdict
from dotenv import load_dotenv
from src.splunk_soar.client import SoarClient

# Load environment variables
load_dotenv()

# Initialize SOAR client
client = SoarClient(
    url=os.getenv('SOAR_URL'),
    token=os.getenv('SOAR_TOKEN'),
    verify=os.getenv('SOAR_VERIFY_SSL', 'false').lower() == 'true',
    read_only=True
)

print("="*80)
print("SOAR CONTAINER STATISTICS ANALYSIS")
print("="*80)
print(f"Analysis started at: {datetime.now()}\n")

# Statistics collectors
total_containers = 0
my_test_containers = 0
other_containers = 0

status_counts = defaultdict(int)
label_counts = defaultdict(int)
severity_counts = defaultdict(int)
owner_counts = defaultdict(int)
assigned_count = 0
unassigned_count = 0

# Containers created by tag
shanto_tagged = []

print("Fetching all containers (this may take a moment)...")

# Paginate through all containers
page = 0
page_size = 100

while True:
    try:
        response = client.containers.list(page=page, page_size=page_size, sort='-id')
        
        if not response or 'data' not in response:
            break
            
        containers = response['data']
        
        if not containers:
            break
        
        for container in containers:
            total_containers += 1
            
            # Check if this is one of our test containers
            tags = container.get('tags', [])
            if 'shanto' in tags:
                my_test_containers += 1
                shanto_tagged.append({
                    'id': container.get('id'),
                    'name': container.get('name'),
                    'status': container.get('status'),
                    'owner': container.get('owner_name')
                })
            else:
                other_containers += 1
            
            # Status analysis
            status = container.get('status', 'unknown')
            status_counts[status] += 1
            
            # Label analysis
            label = container.get('label', 'unknown')
            label_counts[label] += 1
            
            # Severity analysis
            severity = container.get('severity', 'unknown')
            severity_counts[severity] += 1
            
            # Owner/Assignment analysis
            owner = container.get('owner_name')
            if owner:
                assigned_count += 1
                owner_counts[owner] += 1
            else:
                unassigned_count += 1
        
        # Progress indicator
        if total_containers % 500 == 0:
            print(f"  Processed {total_containers} containers...")
        
        # Check if we've fetched all
        if len(containers) < page_size:
            break
            
        page += 1
        
    except Exception as e:
        print(f"Error fetching page {page}: {e}")
        break

print(f"\nTotal containers processed: {total_containers}\n")

# Generate report
report_lines = []

report_lines.append("="*80)
report_lines.append("CONTAINER STATISTICS REPORT")
report_lines.append("="*80)
report_lines.append(f"Generated: {datetime.now()}")
report_lines.append(f"Total Containers: {total_containers:,}")
report_lines.append("")

# Test containers vs others
report_lines.append("-"*80)
report_lines.append("CONTAINER BREAKDOWN")
report_lines.append("-"*80)
report_lines.append(f"Test Containers (tagged 'shanto'): {my_test_containers:,} ({my_test_containers/total_containers*100:.2f}%)")
report_lines.append(f"Other Containers: {other_containers:,} ({other_containers/total_containers*100:.2f}%)")
report_lines.append("")

# Assignment statistics
report_lines.append("-"*80)
report_lines.append("ASSIGNMENT STATUS")
report_lines.append("-"*80)
report_lines.append(f"Assigned Containers: {assigned_count:,} ({assigned_count/total_containers*100:.2f}%)")
report_lines.append(f"Unassigned Containers: {unassigned_count:,} ({unassigned_count/total_containers*100:.2f}%)")
report_lines.append("")

# Top owners
if owner_counts:
    report_lines.append("Top 10 Owners by Container Count:")
    sorted_owners = sorted(owner_counts.items(), key=lambda x: x[1], reverse=True)[:10]
    for owner, count in sorted_owners:
        report_lines.append(f"  - {owner}: {count:,} containers ({count/total_containers*100:.2f}%)")
    report_lines.append("")

# Status breakdown
report_lines.append("-"*80)
report_lines.append("STATUS BREAKDOWN")
report_lines.append("-"*80)
sorted_statuses = sorted(status_counts.items(), key=lambda x: x[1], reverse=True)
for status, count in sorted_statuses:
    report_lines.append(f"  {status.upper()}: {count:,} ({count/total_containers*100:.2f}%)")
report_lines.append("")

# Label breakdown
report_lines.append("-"*80)
report_lines.append("LABEL BREAKDOWN")
report_lines.append("-"*80)
sorted_labels = sorted(label_counts.items(), key=lambda x: x[1], reverse=True)
for label, count in sorted_labels:
    report_lines.append(f"  {label}: {count:,} ({count/total_containers*100:.2f}%)")
report_lines.append("")

# Severity breakdown
report_lines.append("-"*80)
report_lines.append("SEVERITY BREAKDOWN")
report_lines.append("-"*80)
sorted_severities = sorted(severity_counts.items(), key=lambda x: x[1], reverse=True)
for severity, count in sorted_severities:
    report_lines.append(f"  {severity.upper()}: {count:,} ({count/total_containers*100:.2f}%)")
report_lines.append("")

# Test containers detail
if shanto_tagged:
    report_lines.append("-"*80)
    report_lines.append("TEST CONTAINERS CREATED (tagged 'shanto')")
    report_lines.append("-"*80)
    for container in shanto_tagged:
        report_lines.append(f"  ID {container['id']}: {container['name']}")
        report_lines.append(f"    Status: {container['status']}, Owner: {container['owner'] or 'Unassigned'}")
    report_lines.append("")

# Key insights
report_lines.append("-"*80)
report_lines.append("KEY INSIGHTS")
report_lines.append("-"*80)

# Most common status
most_common_status = max(status_counts.items(), key=lambda x: x[1])
report_lines.append(f"  - Most common status: '{most_common_status[0]}' ({most_common_status[1]:,} containers)")

# Most common label
most_common_label = max(label_counts.items(), key=lambda x: x[1])
report_lines.append(f"  - Most common label: '{most_common_label[0]}' ({most_common_label[1]:,} containers)")

# Most common severity
most_common_severity = max(severity_counts.items(), key=lambda x: x[1])
report_lines.append(f"  - Most common severity: '{most_common_severity[0]}' ({most_common_severity[1]:,} containers)")

# Assignment rate
assignment_rate = (assigned_count / total_containers * 100) if total_containers > 0 else 0
report_lines.append(f"  - Assignment rate: {assignment_rate:.2f}%")

if owner_counts:
    most_active_owner = max(owner_counts.items(), key=lambda x: x[1])
    report_lines.append(f"  - Most active owner: '{most_active_owner[0]}' ({most_active_owner[1]:,} containers)")

report_lines.append("")
report_lines.append("="*80)

# Print and save report
report_text = "\n".join(report_lines)
print(report_text)

# Save to file
with open('container_statistics_report.txt', 'w') as f:
    f.write(report_text)

print(f"\nReport saved to: container_statistics_report.txt")

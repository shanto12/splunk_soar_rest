"""
Find all playbook runs in the last 1 hour with detailed insights.
Uses read operations only.
"""

import os
from datetime import datetime, timedelta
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

print("Searching for playbook runs in the last 1 hour...")
print(f"Current time (UTC): {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')}\n")

# Calculate time 1 hour ago
one_hour_ago = datetime.utcnow() - timedelta(hours=1)
one_hour_ago_str = one_hour_ago.strftime('%Y-%m-%dT%H:%M:%S.%fZ')

print(f"Searching from: {one_hour_ago_str}\n")

# Get playbook runs from the last hour
try:
    playbook_runs_result = client.playbooks.list(
        _filter_start_time__gte=f'"{one_hour_ago_str}"',
        page_size=1000,
        sort='-start_time'
    )
    
    playbook_runs = []
    playbook_details_cache = {}
    playbook_stats = defaultdict(lambda: {
        'count': 0,
        'successful': 0,
        'failed': 0,
        'running': 0,
        'playbook_name': '',
        'runs': []
    })
    
    if isinstance(playbook_runs_result, dict):
        runs = playbook_runs_result.get('data', [])
        total_runs = len(runs)
        
        print(f"Found {total_runs} playbook runs in the last hour")
        print("Gathering playbook details...\n")
        
        for run in runs:
            playbook_id = run.get('playbook')
            run_id = run.get('id')
            status = run.get('status', 'unknown')
            
            # Get playbook details if not cached
            if playbook_id and playbook_id not in playbook_details_cache:
                try:
                    pb_details = client.playbooks.get_playbook_details(playbook_id)
                    playbook_details_cache[playbook_id] = pb_details
                except Exception as e:
                    playbook_details_cache[playbook_id] = {'name': f'Playbook {playbook_id}'}
            
            playbook_name = playbook_details_cache.get(playbook_id, {}).get('name', f'Playbook {playbook_id}')
            
            # Collect run info
            run_info = {
                'run_id': run_id,
                'playbook_id': playbook_id,
                'playbook_name': playbook_name,
                'status': status,
                'start_time': run.get('start_time'),
                'end_time': run.get('end_time'),
                'container_id': run.get('container'),
                'message': run.get('message', ''),
                'cancelled': run.get('cancelled', False),
                'test_mode': run.get('test_mode', False)
            }
            
            playbook_runs.append(run_info)
            
            # Update statistics
            playbook_stats[playbook_id]['count'] += 1
            playbook_stats[playbook_id]['playbook_name'] = playbook_name
            playbook_stats[playbook_id]['runs'].append(run_info)
            
            if status == 'success':
                playbook_stats[playbook_id]['successful'] += 1
            elif status == 'failed':
                playbook_stats[playbook_id]['failed'] += 1
            elif status == 'running':
                playbook_stats[playbook_id]['running'] += 1
        
        # Display results
        print(f"\n{'='*80}")
        print(f"PLAYBOOK RUNS IN THE LAST HOUR")
        print(f"{'='*80}\n")
        
        output_lines = []
        output_lines.append("PLAYBOOK RUNS IN THE LAST HOUR")
        output_lines.append("="*80)
        output_lines.append(f"Analysis time: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC")
        output_lines.append(f"Search period: Last 1 hour (from {one_hour_ago_str})")
        output_lines.append(f"Total playbook runs found: {total_runs}")
        output_lines.append(f"Unique playbooks executed: {len(playbook_stats)}")
        output_lines.append("="*80)
        output_lines.append("")
        
        print(f"Total playbook runs: {total_runs}")
        print(f"Unique playbooks: {len(playbook_stats)}\n")
        
        # Summary by playbook
        print(f"{'='*80}")
        print("SUMMARY BY PLAYBOOK")
        print(f"{'='*80}\n")
        output_lines.append("="*80)
        output_lines.append("SUMMARY BY PLAYBOOK")
        output_lines.append("="*80)
        output_lines.append("")
        
        # Sort by run count
        sorted_playbooks = sorted(playbook_stats.items(), key=lambda x: x[1]['count'], reverse=True)
        
        for i, (pb_id, stats) in enumerate(sorted_playbooks, 1):
            info = f"{i}. Playbook: {stats['playbook_name']}"
            print(info)
            output_lines.append(info)
            
            info = f"   ID: {pb_id}"
            print(info)
            output_lines.append(info)
            
            info = f"   Total Runs: {stats['count']}"
            print(info)
            output_lines.append(info)
            
            info = f"   Successful: {stats['successful']}, Failed: {stats['failed']}, Running: {stats['running']}"
            print(info)
            output_lines.append(info)
            
            # Calculate success rate
            if stats['count'] > 0:
                success_rate = (stats['successful'] / stats['count']) * 100
                info = f"   Success Rate: {success_rate:.1f}%"
                print(info)
                output_lines.append(info)
            
            print()
            output_lines.append("")
        
        # Detailed run information
        print(f"\n{'='*80}")
        print("DETAILED RUN INFORMATION")
        print(f"{'='*80}\n")
        output_lines.append("="*80)
        output_lines.append("DETAILED RUN INFORMATION")
        output_lines.append("="*80)
        output_lines.append("")
        
        # Sort runs by start time (most recent first)
        sorted_runs = sorted(playbook_runs, key=lambda x: x['start_time'] or '', reverse=True)
        
        for i, run in enumerate(sorted_runs, 1):
            info = f"{i}. Run ID: {run['run_id']}"
            print(info)
            output_lines.append(info)
            
            info = f"   Playbook: {run['playbook_name']} (ID: {run['playbook_id']})"
            print(info)
            output_lines.append(info)
            
            info = f"   Container ID: {run['container_id']}"
            print(info)
            output_lines.append(info)
            
            info = f"   Status: {run['status']}"
            print(info)
            output_lines.append(info)
            
            info = f"   Start Time: {run['start_time']}"
            print(info)
            output_lines.append(info)
            
            if run['end_time']:
                info = f"   End Time: {run['end_time']}"
                print(info)
                output_lines.append(info)
                
                # Calculate duration
                try:
                    start = datetime.fromisoformat(run['start_time'].replace('Z', '+00:00'))
                    end = datetime.fromisoformat(run['end_time'].replace('Z', '+00:00'))
                    duration = (end - start).total_seconds()
                    info = f"   Duration: {duration:.2f} seconds"
                    print(info)
                    output_lines.append(info)
                except:
                    pass
            
            if run['message']:
                info = f"   Message: {run['message'][:100]}"
                print(info)
                output_lines.append(info)
            
            if run['cancelled']:
                info = f"   ⚠️ Cancelled: Yes"
                print(info)
                output_lines.append(info)
            
            if run['test_mode']:
                info = f"   🧪 Test Mode: Yes"
                print(info)
                output_lines.append(info)
            
            print()
            output_lines.append("")
        
        # Insights
        print(f"\n{'='*80}")
        print("INSIGHTS & STATISTICS")
        print(f"{'='*80}\n")
        output_lines.append("="*80)
        output_lines.append("INSIGHTS & STATISTICS")
        output_lines.append("="*80)
        output_lines.append("")
        
        # Status distribution
        status_counts = defaultdict(int)
        for run in playbook_runs:
            status_counts[run['status']] += 1
        
        print("Status Distribution:")
        output_lines.append("Status Distribution:")
        for status, count in sorted(status_counts.items(), key=lambda x: x[1], reverse=True):
            percentage = (count / total_runs * 100) if total_runs > 0 else 0
            info = f"  {status}: {count} ({percentage:.1f}%)"
            print(info)
            output_lines.append(info)
        
        print()
        output_lines.append("")
        
        # Most active playbook
        if sorted_playbooks:
            most_active = sorted_playbooks[0]
            info = f"Most Active Playbook: {most_active[1]['playbook_name']} ({most_active[1]['count']} runs)"
            print(info)
            output_lines.append(info)
        
        # Failed runs
        failed_runs = [r for r in playbook_runs if r['status'] == 'failed']
        if failed_runs:
            info = f"Failed Runs: {len(failed_runs)}"
            print(info)
            output_lines.append(info)
            
            print("\nFailed Playbooks:")
            output_lines.append("")
            output_lines.append("Failed Playbooks:")
            for run in failed_runs[:5]:  # Show first 5 failed runs
                info = f"  - {run['playbook_name']} (Run ID: {run['run_id']}, Container: {run['container_id']})"
                print(info)
                output_lines.append(info)
        
        # Save to file
        with open('playbook_runs_last_hour.txt', 'w', encoding='utf-8') as f:
            f.write('\n'.join(output_lines))
        
        print(f"\n{'='*80}")
        print("Results saved to: playbook_runs_last_hour.txt")
        print(f"{'='*80}")
        
    else:
        print("Unexpected response format")
        
except Exception as e:
    print(f"Error fetching playbook runs: {e}")
    import traceback
    traceback.print_exc()

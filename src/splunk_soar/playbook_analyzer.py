"""
Playbook Analyzer module for analyzing SOAR playbooks across multiple runs.

This module provides functionality to analyze playbook performance, reliability,
and code quality across multiple container executions.
"""

from typing import Dict, Any, List, Optional
import json
from datetime import datetime


class PlaybookAnalyzer:
    """
    Analyzer for SOAR playbooks across multiple runs.
    
    Provides insights into:
    - Success/failure patterns
    - Performance metrics
    - Common failure points
    - Code quality issues
    """
    
    def __init__(self, client):
        """
        Initialize playbook analyzer.
        
        Args:
            client: SoarClient instance (should be in read-only mode)
        """
        self.client = client
    
    def find_playbook(self, identifier: str) -> Optional[Dict[str, Any]]:
        """
        Find playbook by name or ID.
        
        Args:
            identifier: Playbook name or ID
            
        Returns:
            Playbook details or None if not found
        """
        try:
            # Try as ID first
            playbook_id = int(identifier)
            return self.client.playbooks.get(playbook_id)
        except (ValueError, TypeError):
            # Search by name
            result = self.client.playbooks.list(_filter_name=identifier)
            if result.get('data') and len(result['data']) > 0:
                return result['data'][0]
            return None
    
    def get_playbook_runs(self, playbook_id: int, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get recent runs of a playbook.
        
        Args:
            playbook_id: Playbook ID
            limit: Maximum number of runs to fetch
            
        Returns:
            List of playbook run details
        """
        try:
            # Get playbook runs sorted by most recent
            result = self.client.playbook_runs.list(
                _filter_playbook=playbook_id,
                sort='start_time',
                order='desc',
                page_size=limit
            )
            return result.get('data', [])
        except Exception as e:
            print(f"Error fetching playbook runs: {e}")
            return []
    
    def collect_run_details(self, runs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Collect detailed information for each run.
        
        Args:
            runs: List of playbook runs
            
        Returns:
            List of detailed run information
        """
        detailed_runs = []
        
        for run in runs:
            try:
                run_id = run.get('id')
                container_id = run.get('container')
                
                # Calculate duration
                start_time = run.get('start_time')
                end_time = run.get('end_time')
                duration = None
                if start_time and end_time:
                    try:
                        start = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
                        end = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
                        duration = (end - start).total_seconds()
                    except:
                        pass
                
                # Get action runs for this playbook run
                action_runs = []
                try:
                    container = self.client.containers.get(container_id)
                    playbook_runs = self.client.containers.get_playbook_runs(container_id)
                    
                    # Find this specific run and get its actions
                    for pr in playbook_runs.get('data', []):
                        if pr.get('id') == run_id:
                            action_runs = pr.get('action_runs', [])
                            break
                except Exception as e:
                    print(f"Error fetching action runs for run {run_id}: {e}")
                
                detailed_run = {
                    'run_id': run_id,
                    'container_id': container_id,
                    'status': run.get('status'),
                    'start_time': start_time,
                    'end_time': end_time,
                    'duration': duration,
                    'message': run.get('message', ''),
                    'action_runs': action_runs,
                    'run_data': run
                }
                
                detailed_runs.append(detailed_run)
                
            except Exception as e:
                print(f"Error processing run: {e}")
                continue
        
        return detailed_runs
    
    def analyze_patterns(self, run_details: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyze patterns in playbook runs.
        
        Args:
            run_details: List of detailed run information
            
        Returns:
            Pattern analysis results
        """
        total_runs = len(run_details)
        if total_runs == 0:
            return {
                'total_runs': 0,
                'success_count': 0,
                'failure_count': 0,
                'success_rate': 0.0
            }
        
        success_count = sum(1 for r in run_details if r['status'] == 'success')
        failure_count = total_runs - success_count
        success_rate = (success_count / total_runs) * 100
        
        # Calculate average duration
        durations = [r['duration'] for r in run_details if r['duration'] is not None]
        avg_duration = sum(durations) / len(durations) if durations else 0
        
        # Find common failure points (actions that fail frequently)
        action_failures = {}
        for run in run_details:
            if run['status'] != 'success':
                for action in run.get('action_runs', []):
                    action_name = action.get('action', 'unknown')
                    if action_name not in action_failures:
                        action_failures[action_name] = {'count': 0, 'total': 0}
                    action_failures[action_name]['count'] += 1
            
            # Count total occurrences of each action
            for action in run.get('action_runs', []):
                action_name = action.get('action', 'unknown')
                if action_name not in action_failures:
                    action_failures[action_name] = {'count': 0, 'total': 0}
                action_failures[action_name]['total'] += 1
        
        # Calculate failure rates
        common_failure_points = []
        for action_name, stats in action_failures.items():
            if stats['total'] > 0:
                failure_rate = (stats['count'] / stats['total']) * 100
                if failure_rate > 0:
                    common_failure_points.append({
                        'action': action_name,
                        'failures': stats['count'],
                        'total': stats['total'],
                        'failure_rate': round(failure_rate, 1)
                    })
        
        # Sort by failure rate
        common_failure_points.sort(key=lambda x: x['failure_rate'], reverse=True)
        
        return {
            'total_runs': total_runs,
            'success_count': success_count,
            'failure_count': failure_count,
            'success_rate': round(success_rate, 1),
            'avg_duration': round(avg_duration, 2) if avg_duration else None,
            'common_failure_points': common_failure_points[:5],  # Top 5
            'run_details': run_details
        }
    
    def format_for_ai_analysis(
        self,
        playbook: Dict[str, Any],
        playbook_source: Dict[str, Any],
        patterns: Dict[str, Any],
        custom_prompt: str = None
    ) -> str:
        """
        Format playbook data for AI analysis.
        
        Args:
            playbook: Playbook details
            playbook_source: Playbook source code
            patterns: Pattern analysis results
            custom_prompt: Optional custom prompt
            
        Returns:
            Formatted text for AI analysis
        """
        report = []
        
        # Header
        report.append("="*70)
        report.append("PLAYBOOK ANALYSIS REQUEST")
        report.append("="*70)
        report.append("")
        
        # Custom prompt
        if custom_prompt:
            report.append(f"Analysis Request: {custom_prompt}")
            report.append("")
        
        # Playbook info
        report.append("PLAYBOOK INFORMATION")
        report.append("-" * 70)
        report.append(f"Name: {playbook.get('name', 'Unknown')}")
        report.append(f"ID: {playbook.get('id')}")
        report.append(f"Description: {playbook.get('description', 'N/A')}")
        report.append(f"Active: {playbook.get('active', False)}")
        report.append("")
        
        # Statistics
        report.append("RUN STATISTICS")
        report.append("-" * 70)
        report.append(f"Total Runs Analyzed: {patterns['total_runs']}")
        report.append(f"Successful Runs: {patterns['success_count']}")
        report.append(f"Failed Runs: {patterns['failure_count']}")
        report.append(f"Success Rate: {patterns['success_rate']}%")
        if patterns['avg_duration']:
            report.append(f"Average Duration: {patterns['avg_duration']} seconds")
        report.append("")
        
        # Common failure points
        if patterns['common_failure_points']:
            report.append("COMMON FAILURE POINTS")
            report.append("-" * 70)
            for point in patterns['common_failure_points']:
                report.append(f"- {point['action']}: {point['failure_rate']}% failure rate ({point['failures']}/{point['total']} runs)")
            report.append("")
        
        # Recent runs
        report.append("RECENT RUN HISTORY")
        report.append("-" * 70)
        for i, run in enumerate(patterns['run_details'][:5], 1):
            status_icon = "✓" if run['status'] == 'success' else "✗"
            report.append(f"{i}. {status_icon} Container {run['container_id']} - {run['status']}")
            if run['duration']:
                report.append(f"   Duration: {run['duration']} seconds")
            if run['message']:
                report.append(f"   Message: {run['message']}")
        report.append("")
        
        # Playbook source code
        report.append("PLAYBOOK SOURCE CODE")
        report.append("-" * 70)
        source_code = playbook_source.get('python', playbook_source.get('code', ''))
        if source_code:
            report.append(source_code)
        else:
            report.append("Source code not available")
        report.append("")
        
        report.append("="*70)
        report.append("END OF PLAYBOOK ANALYSIS DATA")
        report.append("="*70)
        
        return "\n".join(report)
    
    def analyze_with_ai(
        self,
        playbook_id: int,
        ai_provider: str = "grok",
        api_key: str = None,
        model: str = None,
        run_limit: int = 10,
        custom_prompt: str = None,
        agentic_mode: bool = True
    ) -> Dict[str, Any]:
        """
        Analyze playbook with AI.
        
        Args:
            playbook_id: Playbook ID to analyze
            ai_provider: AI provider to use
            api_key: API key for the provider
            model: Model to use
            run_limit: Number of runs to analyze
            custom_prompt: Custom analysis prompt
            agentic_mode: Enable agentic AI (iterative API calls)
            
        Returns:
            Analysis results
        """
        from .diagnostics import ContainerDiagnostics
        
        # Get playbook details
        playbook = self.client.playbooks.get(playbook_id)
        if not playbook:
            return {
                'success': False,
                'error': f'Playbook {playbook_id} not found'
            }
        
        # Get playbook source
        playbook_source = self.client.playbooks.get_playbook_python_source(playbook_id)
        
        # Get playbook runs
        runs = self.get_playbook_runs(playbook_id, run_limit)
        if not runs:
            return {
                'success': False,
                'error': f'No runs found for playbook {playbook_id}'
            }
        
        # Collect detailed run information
        run_details = self.collect_run_details(runs)
        
        # Analyze patterns
        patterns = self.analyze_patterns(run_details)
        
        # Format for AI
        formatted_data = self.format_for_ai_analysis(
            playbook,
            playbook_source,
            patterns,
            custom_prompt
        )
        
        # Use ContainerDiagnostics for AI analysis (reuse existing AI integration)
        diag = ContainerDiagnostics(self.client)
        
        if agentic_mode:
            # Use agentic AI for iterative analysis
            # Create a mock diagnostics dict to use the existing method
            mock_diagnostics = {
                'playbook_analysis': True,
                'formatted_report': formatted_data
            }
            
            # For now, use the standard AI analysis
            # TODO: Implement agentic mode for playbook analysis
            result = diag._analyze_with_grok(formatted_data, api_key, model)
        else:
            # Standard AI analysis
            result = diag._analyze_with_grok(formatted_data, api_key, model)
        
        if result.get('success'):
            return {
                'success': True,
                'playbook_info': {
                    'id': playbook.get('id'),
                    'name': playbook.get('name'),
                    'description': playbook.get('description')
                },
                'statistics': {
                    'total_runs': patterns['total_runs'],
                    'success_count': patterns['success_count'],
                    'failure_count': patterns['failure_count'],
                    'success_rate': patterns['success_rate'],
                    'avg_duration': patterns['avg_duration']
                },
                'common_failure_points': patterns['common_failure_points'],
                'run_details': run_details,
                'analysis': result['analysis'],
                'provider': result['provider'],
                'model': result['model']
            }
        else:
            return result

"""
Tool executor for SOAR API methods called by agentic AI.

This module executes the actual SOAR API calls when the AI requests them.
"""

from typing import Dict, Any
import json


class ToolExecutor:
    """Executes SOAR API tools called by the AI."""
    
    def __init__(self, soar_client):
        """
        Initialize tool executor.
        
        Args:
            soar_client: SoarClient instance (should be in read-only mode)
        """
        self.client = soar_client
        
        # Map tool names to methods
        self.tool_map = {
            "get_container_details": self._get_container_details,
            "get_playbook_run_details": self._get_playbook_run_details,
            "get_action_results": self._get_action_results,
            "get_artifact_details": self._get_artifact_details,
            "list_container_artifacts": self._list_container_artifacts,
            "get_playbook_source": self._get_playbook_source,
            "get_custom_function_source": self._get_custom_function_source,
            "get_app_details": self._get_app_details,
            "list_container_notes": self._list_container_notes,
            "get_app_run_details": self._get_app_run_details,
            "get_playbook_runs_history": self._get_playbook_runs_history,
            "get_playbook_statistics": self._get_playbook_statistics,
            "compare_playbook_runs": self._compare_playbook_runs,
        }
    
    def execute_tool(self, tool_name: str, parameters: dict) -> dict:
        """
        Execute a tool and return results.
        
        Args:
            tool_name: Name of the tool to execute
            parameters: Parameters for the tool
            
        Returns:
            Tool execution results or error
        """
        if tool_name not in self.tool_map:
            return {
                "error": f"Unknown tool: {tool_name}",
                "available_tools": list(self.tool_map.keys())
            }
        
        try:
            result = self.tool_map[tool_name](**parameters)
            return {
                "success": True,
                "data": result
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "tool": tool_name,
                "parameters": parameters
            }
    
    def _get_container_details(self, container_id: int) -> dict:
        """Get container details."""
        return self.client.containers.get(container_id)
    
    def _get_playbook_run_details(self, container_id: int, playbook_run_id: int = None) -> dict:
        """Get playbook run details."""
        runs = self.client.containers.get_playbook_runs(container_id)
        
        if playbook_run_id:
            # Filter to specific run
            all_runs = runs.get('data', [])
            for run in all_runs:
                if run.get('id') == playbook_run_id:
                    return run
            return {"error": f"Playbook run {playbook_run_id} not found"}
        
        return runs
    
    def _get_action_results(self, action_run_id: int) -> dict:
        """Get action results."""
        return self.client.actions.get_action_results(action_run_id)
    
    def _get_artifact_details(self, artifact_id: int) -> dict:
        """Get artifact details."""
        return self.client.artifacts.get(artifact_id)
    
    def _list_container_artifacts(self, container_id: int) -> dict:
        """List all artifacts in a container."""
        return self.client.artifacts.list(_filter_container=container_id)
    
    def _get_playbook_source(self, playbook_id: int) -> dict:
        """Get playbook source code."""
        return self.client.playbooks.get_playbook_python_source(playbook_id)
    
    def _get_custom_function_source(self, function_id: int) -> dict:
        """Get custom function source code."""
        func_details = self.client.custom_functions.get(function_id)
        return {
            "id": function_id,
            "name": func_details.get('name'),
            "code": func_details.get('code', func_details.get('python', '')),
            "details": func_details
        }
    
    def _get_app_details(self, app_id: int) -> dict:
        """Get app details."""
        return self.client.apps.get(app_id)
    
    def _list_container_notes(self, container_id: int) -> dict:
        """List container notes."""
        return self.client.notes.list_by_container(container_id)
    
    def _get_app_run_details(self, app_run_id: int) -> dict:
        """Get app run details."""
        # Note: This endpoint might need to be accessed differently
        # depending on SOAR API structure
        try:
            return self.client.actions.get_app_runs(app_run_id)
        except Exception as e:
            return {"error": f"Could not retrieve app run details: {e}"}
    
    def _get_playbook_runs_history(self, playbook_id: int, limit: int = 10) -> dict:
        """Get all runs of a playbook across containers."""
        try:
            result = self.client.playbook_runs.list(
                _filter_playbook=playbook_id,
                sort='start_time',
                order='desc',
                page_size=limit
            )
            return result
        except Exception as e:
            return {"error": f"Could not retrieve playbook runs: {e}"}
    
    def _get_playbook_statistics(self, playbook_id: int) -> dict:
        """Get statistics for a playbook."""
        try:
            # Get recent runs
            runs_result = self.client.playbook_runs.list(
                _filter_playbook=playbook_id,
                sort='start_time',
                order='desc',
                page_size=20
            )
            
            runs = runs_result.get('data', [])
            total = len(runs)
            
            if total == 0:
                return {
                    "total_runs": 0,
                    "success_count": 0,
                    "failure_count": 0,
                    "success_rate": 0.0
                }
            
            success_count = sum(1 for r in runs if r.get('status') == 'success')
            failure_count = total - success_count
            success_rate = (success_count / total) * 100
            
            return {
                "total_runs": total,
                "success_count": success_count,
                "failure_count": failure_count,
                "success_rate": round(success_rate, 1),
                "recent_runs": runs[:5]  # Include 5 most recent
            }
        except Exception as e:
            return {"error": f"Could not calculate statistics: {e}"}
    
    def _compare_playbook_runs(self, playbook_id: int, success_run_id: int, failed_run_id: int) -> dict:
        """Compare successful vs failed playbook runs."""
        try:
            # Get both runs
            success_run = self.client.playbook_runs.get(success_run_id)
            failed_run = self.client.playbook_runs.get(failed_run_id)
            
            # Get action runs for both
            success_container = success_run.get('container')
            failed_container = failed_run.get('container')
            
            success_actions = []
            failed_actions = []
            
            if success_container:
                success_pb_runs = self.client.containers.get_playbook_runs(success_container)
                for pr in success_pb_runs.get('data', []):
                    if pr.get('id') == success_run_id:
                        success_actions = pr.get('action_runs', [])
                        break
            
            if failed_container:
                failed_pb_runs = self.client.containers.get_playbook_runs(failed_container)
                for pr in failed_pb_runs.get('data', []):
                    if pr.get('id') == failed_run_id:
                        failed_actions = pr.get('action_runs', [])
                        break
            
            return {
                "success_run": {
                    "id": success_run_id,
                    "container": success_container,
                    "status": success_run.get('status'),
                    "message": success_run.get('message'),
                    "action_count": len(success_actions),
                    "actions": success_actions
                },
                "failed_run": {
                    "id": failed_run_id,
                    "container": failed_container,
                    "status": failed_run.get('status'),
                    "message": failed_run.get('message'),
                    "action_count": len(failed_actions),
                    "actions": failed_actions
                },
                "comparison": {
                    "action_count_diff": len(success_actions) - len(failed_actions),
                    "different_actions": len(success_actions) != len(failed_actions)
                }
            }
        except Exception as e:
            return {"error": f"Could not compare runs: {e}"}

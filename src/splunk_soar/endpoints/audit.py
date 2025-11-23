from typing import Dict, Any, List, Optional

class AuditEndpoint:
    """
    Endpoint for audit logging and tracking.
    """
    
    def __init__(self, client):
        self.client = client
        self.endpoint = '/rest/audit'

    def list(self, **kwargs) -> Dict[str, Any]:
        """
        List audit logs with optional filtering.

        Args:
            **kwargs: Query parameters for filtering (e.g., _filter_user_id, _filter_action).

        Returns:
            Dict[str, Any]: The list of audit logs (normalized to dict format).
        """
        result = self.client.get(self.endpoint, params=kwargs)
        
        # Normalize response: some SOAR versions return list instead of dict
        if isinstance(result, list):
            return {
                'count': len(result),
                'data': result,
                'num_pages': 1
            }
        
        return result

    def get(self, audit_id: int) -> Dict[str, Any]:
        """
        Get an audit log entry by ID.

        Args:
            audit_id (int): The ID of the audit log entry.

        Returns:
            Dict[str, Any]: The audit log data.
        """
        return self.client.get(f"{self.endpoint}/{audit_id}")

    def list_by_user(self, user_id: int, **kwargs) -> Dict[str, Any]:
        """
        List audit logs for a specific user.

        Args:
            user_id (int): The ID of the user.
            **kwargs: Additional query parameters.

        Returns:
            Dict[str, Any]: The list of audit logs for the user.
        """
        return self.list(_filter_user_id=user_id, **kwargs)

    def list_by_action(self, action: str, **kwargs) -> Dict[str, Any]:
        """
        List audit logs for a specific action type.

        Args:
            action (str): The action type (e.g., 'create', 'update', 'delete').
            **kwargs: Additional query parameters.

        Returns:
            Dict[str, Any]: The list of audit logs for the action.
        """
        return self.list(_filter_action=f'"{action}"', **kwargs)

    def list_by_object_type(self, object_type: str, **kwargs) -> Dict[str, Any]:
        """
        List audit logs for a specific object type.

        Args:
            object_type (str): The object type (e.g., 'container', 'artifact').
            **kwargs: Additional query parameters.

        Returns:
            Dict[str, Any]: The list of audit logs for the object type.
        """
        return self.list(_filter_object_type=f'"{object_type}"', **kwargs)

    def list_recent(self, limit: int = 100) -> Dict[str, Any]:
        """
        List recent audit logs.

        Args:
            limit (int): Maximum number of logs to return.

        Returns:
            Dict[str, Any]: The list of recent audit logs.
        """
        return self.list(page_size=limit, sort='id', order='desc')

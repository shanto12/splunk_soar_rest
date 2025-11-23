from typing import Dict, Any, List, Optional

class RoleEndpoint:
    """
    Endpoint for managing roles and permissions.
    """
    
    def __init__(self, client):
        self.client = client
        self.role_endpoint = '/rest/role'
        self.permission_endpoint = '/rest/permission'

    # Role Operations
    def create(self, name: str, permissions: List[int] = None, **kwargs) -> Dict[str, Any]:
        """
        Create a new role.

        Args:
            name (str): The name of the role.
            permissions (List[int], optional): List of permission IDs.
            **kwargs: Additional fields.

        Returns:
            Dict[str, Any]: The created role data.
        """
        data = {
            'name': name,
            **kwargs
        }
        if permissions:
            data['permissions'] = permissions
        return self.client.post(self.role_endpoint, json=data)

    def get(self, role_id: int) -> Dict[str, Any]:
        """
        Get a role by ID.

        Args:
            role_id (int): The ID of the role.

        Returns:
            Dict[str, Any]: The role data.
        """
        return self.client.get(f"{self.role_endpoint}/{role_id}")

    def list(self, **kwargs) -> Dict[str, Any]:
        """
        List roles with optional filtering.

        Args:
            **kwargs: Query parameters for filtering.

        Returns:
            Dict[str, Any]: The list of roles.
        """
        return self.client.get(self.role_endpoint, params=kwargs)

    def update(self, role_id: int, **kwargs) -> Dict[str, Any]:
        """
        Update a role.

        Args:
            role_id (int): The ID of the role.
            **kwargs: Fields to update.

        Returns:
            Dict[str, Any]: The updated role data.
        """
        return self.client.post(f"{self.role_endpoint}/{role_id}", json=kwargs)

    def delete(self, role_id: int) -> Dict[str, Any]:
        """
        Delete a role.

        Args:
            role_id (int): The ID of the role.

        Returns:
            Dict[str, Any]: The response from the delete operation.
        """
        return self.client.delete(f"{self.role_endpoint}/{role_id}")

from typing import Dict, Any, List, Optional

class ContainerEndpoint:
    def __init__(self, client):
        self.client = client
        self.endpoint = '/rest/container'

    def create(self, name: str, label: str, **kwargs) -> Dict[str, Any]:
        """
        Create a new container.

        Args:
            name (str): The name of the container.
            label (str): The label of the container (e.g., 'events').
            **kwargs: Additional fields for the container.

        Returns:
            Dict[str, Any]: The created container data.
        """
        data = {
            'name': name,
            'label': label,
            **kwargs
        }
        return self.client.post(self.endpoint, json=data)

    def get(self, container_id: int) -> Dict[str, Any]:
        """
        Get a container by ID.

        Args:
            container_id (int): The ID of the container.

        Returns:
            Dict[str, Any]: The container data.
        """
        return self.client.get(f"{self.endpoint}/{container_id}")

    def list(self, **kwargs) -> Dict[str, Any]:
        """
        List containers with optional filtering.

        Args:
            **kwargs: Query parameters for filtering (e.g., _filter_name='test').

        Returns:
            Dict[str, Any]: The list of containers.
        """
        return self.client.get(self.endpoint, params=kwargs)

    def update(self, container_id: int, **kwargs) -> Dict[str, Any]:
        """
        Update a container.

        Args:
            container_id (int): The ID of the container.
            **kwargs: Fields to update.

        Returns:
            Dict[str, Any]: The updated container data.
        """
        return self.client.post(f"{self.endpoint}/{container_id}", json=kwargs)

    def delete(self, container_id: int) -> Dict[str, Any]:
        """
        Delete a container.

        Args:
            container_id (int): The ID of the container.

        Returns:
            Dict[str, Any]: The response from the delete operation.
        """
        return self.client.delete(f"{self.endpoint}/{container_id}")

    def list_by_label(self, label: str, **kwargs) -> Dict[str, Any]:
        """
        List containers by label.

        Args:
            label (str): The label to filter by.
            **kwargs: Additional query parameters.

        Returns:
            Dict[str, Any]: The list of containers with the specified label.
        """
        return self.list(_filter_label=f'"{label}"', **kwargs)

    def list_by_status(self, status: str, **kwargs) -> Dict[str, Any]:
        """
        List containers by status.

        Args:
            status (str): The status to filter by (e.g., 'new', 'open', 'closed').
            **kwargs: Additional query parameters.

        Returns:
            Dict[str, Any]: The list of containers with the specified status.
        """
        return self.list(_filter_status=f'"{status}"', **kwargs)

    def list_by_severity(self, severity: str, **kwargs) -> Dict[str, Any]:
        """
        List containers by severity.

        Args:
            severity (str): The severity to filter by (e.g., 'low', 'medium', 'high', 'critical').
            **kwargs: Additional query parameters.

        Returns:
            Dict[str, Any]: The list of containers with the specified severity.
        """
        return self.list(_filter_severity=f'"{severity}"', **kwargs)

    def pin(self, container_id: int) -> Dict[str, Any]:
        """
        Pin a container.

        Args:
            container_id (int): The ID of the container to pin.

        Returns:
            Dict[str, Any]: The response from the pin operation.
        """
        return self.client.post('/rest/container_pin', json={'container_id': container_id})

    def unpin(self, container_id: int) -> Dict[str, Any]:
        """
        Unpin a container.

        Args:
            container_id (int): The ID of the container to unpin.

        Returns:
            Dict[str, Any]: The response from the unpin operation.
        """
        # Find the pin ID for this container first
        pins = self.client.get('/rest/container_pin', params={'_filter_container': container_id})
        if pins.get('count', 0) > 0:
            pin_id = pins['data'][0]['id']
            return self.client.delete(f'/rest/container_pin/{pin_id}')
        return {'success': False, 'message': 'Container is not pinned'}

    def get_playbook_runs(self, container_id: int, **kwargs) -> Dict[str, Any]:
        """
        Get all playbook runs that executed on this container.

        Args:
            container_id (int): The ID of the container.
            **kwargs: Additional query parameters.

        Returns:
            Dict[str, Any]: List of playbook runs for this container.
        """
        return self.client.playbooks.list_runs_by_container(container_id, **kwargs)

    def get_action_runs(self, container_id: int, **kwargs) -> Dict[str, Any]:
        """
        Get all action runs that executed on this container.

        Args:
            container_id (int): The ID of the container.
            **kwargs: Additional query parameters.

        Returns:
            Dict[str, Any]: List of action runs for this container.
        """
        return self.client.actions.list(_filter_container=container_id, **kwargs)

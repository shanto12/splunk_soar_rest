from typing import Dict, Any, List, Optional

class ListEndpoint:
    """
    Endpoint for managing custom lists (decided_list).
    Custom lists are used in playbooks for decision-making and tracking information.
    """
    
    def __init__(self, client):
        self.client = client
        self.endpoint = '/rest/decided_list'

    def create(self, name: str, content: List[List[str]], **kwargs) -> Dict[str, Any]:
        """
        Create a new custom list.

        Args:
            name (str): The name of the list.
            content (List[List[str]]): The list content as a 2D array (rows and columns).
            **kwargs: Additional fields for the list.

        Returns:
            Dict[str, Any]: The created list data.
        """
        data = {
            'name': name,
            'content': content,
            **kwargs
        }
        return self.client.post(self.endpoint, json=data)

    def get(self, list_id: int) -> Dict[str, Any]:
        """
        Get a custom list by ID.

        Args:
            list_id (int): The ID of the list.

        Returns:
            Dict[str, Any]: The list data.
        """
        return self.client.get(f"{self.endpoint}/{list_id}")

    def get_by_name(self, name: str) -> Dict[str, Any]:
        """
        Get a custom list by name.

        Args:
            name (str): The name of the list.

        Returns:
            Dict[str, Any]: The list data.
        """
        return self.client.get(self.endpoint, params={'_filter_name': f'"{name}"'})

    def list(self, **kwargs) -> Dict[str, Any]:
        """
        List all custom lists with optional filtering.

        Args:
            **kwargs: Query parameters for filtering.

        Returns:
            Dict[str, Any]: The list of custom lists.
        """
        return self.client.get(self.endpoint, params=kwargs)

    def update(self, list_id: int, content: Optional[List[List[str]]] = None, **kwargs) -> Dict[str, Any]:
        """
        Update a custom list.

        Args:
            list_id (int): The ID of the list.
            content (List[List[str]], optional): New content for the list.
            **kwargs: Fields to update.

        Returns:
            Dict[str, Any]: The updated list data.
        """
        data = {}
        if content is not None:
            data['content'] = content
        data.update(kwargs)
        return self.client.post(f"{self.endpoint}/{list_id}", json=data)

    def add_row(self, list_id: int, row: List[str]) -> Dict[str, Any]:
        """
        Add a row to an existing custom list.

        Args:
            list_id (int): The ID of the list.
            row (List[str]): The row data to add.

        Returns:
            Dict[str, Any]: The updated list data.
        """
        # Get current list
        current_list = self.get(list_id)
        content = current_list.get('content', [])
        content.append(row)
        return self.update(list_id, content=content)

    def delete(self, list_id: int) -> Dict[str, Any]:
        """
        Delete a custom list.

        Args:
            list_id (int): The ID of the list.

        Returns:
            Dict[str, Any]: The response from the delete operation.
        """
        return self.client.delete(f"{self.endpoint}/{list_id}")

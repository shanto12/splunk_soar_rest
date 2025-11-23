from typing import Dict, Any, List, Optional

class VaultEndpoint:
    """
    Endpoint for managing vault documents (file attachments).
    The vault stores files associated with containers.
    """
    
    def __init__(self, client):
        self.client = client
        self.endpoint = '/rest/vault_document'

    def get(self, vault_id: int) -> Dict[str, Any]:
        """
        Get vault document metadata by ID.

        Args:
            vault_id (int): The ID of the vault document.

        Returns:
            Dict[str, Any]: The vault document metadata.
        """
        return self.client.get(f"{self.endpoint}/{vault_id}")

    def list(self, **kwargs) -> Dict[str, Any]:
        """
        List vault documents with optional filtering.

        Args:
            **kwargs: Query parameters for filtering (e.g., _filter_container_id=123).

        Returns:
            Dict[str, Any]: The list of vault documents.
        """
        return self.client.get(self.endpoint, params=kwargs)

    def list_by_container(self, container_id: int) -> Dict[str, Any]:
        """
        List all vault documents for a specific container.

        Args:
            container_id (int): The ID of the container.

        Returns:
            Dict[str, Any]: The list of vault documents for the container.
        """
        return self.list(_filter_container_id=container_id)

    def get_by_hash(self, file_hash: str) -> Dict[str, Any]:
        """
        Get vault document by file hash.

        Args:
            file_hash (str): The SHA1 hash of the file.

        Returns:
            Dict[str, Any]: The vault document data.
        """
        return self.list(_filter_hash=f'"{file_hash}"')

    def delete(self, vault_id: int) -> Dict[str, Any]:
        """
        Delete a vault document.

        Args:
            vault_id (int): The ID of the vault document.

        Returns:
            Dict[str, Any]: The response from the delete operation.
        """
        return self.client.delete(f"{self.endpoint}/{vault_id}")

    def get_file_info(self, vault_id: int) -> Dict[str, Any]:
        """
        Get detailed file information for a vault document.

        Args:
            vault_id (int): The ID of the vault document.

        Returns:
            Dict[str, Any]: Detailed file information.
        """
        doc = self.get(vault_id)
        return {
            'id': doc.get('id'),
            'name': doc.get('name'),
            'size': doc.get('size'),
            'hash': doc.get('hash'),
            'container_id': doc.get('container'),
            'created_time': doc.get('create_time'),
            'metadata': doc.get('metadata', {})
        }

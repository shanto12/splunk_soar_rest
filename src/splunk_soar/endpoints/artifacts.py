from typing import Dict, Any, List, Optional

class ArtifactEndpoint:
    def __init__(self, client):
        self.client = client
        self.endpoint = '/rest/artifact'

    def create(self, container_id: int, cef: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """
        Create a new artifact.

        Args:
            container_id (int): The ID of the container this artifact belongs to.
            cef (Dict[str, Any]): The Common Event Format data for the artifact.
            **kwargs: Additional fields for the artifact (e.g., name, label, severity, run_automation).

        Returns:
            Dict[str, Any]: The created artifact data.
        """
        data = {
            'container_id': container_id,
            'cef': cef,
            **kwargs
        }
        return self.client.post(self.endpoint, json=data)

    def get(self, artifact_id: int) -> Dict[str, Any]:
        """
        Get an artifact by ID.

        Args:
            artifact_id (int): The ID of the artifact.

        Returns:
            Dict[str, Any]: The artifact data.
        """
        return self.client.get(f"{self.endpoint}/{artifact_id}")

    def list(self, **kwargs) -> Dict[str, Any]:
        """
        List artifacts with optional filtering.

        Args:
            **kwargs: Query parameters for filtering (e.g., _filter_container_id=123).

        Returns:
            Dict[str, Any]: The list of artifacts.
        """
        return self.client.get(self.endpoint, params=kwargs)

    def update(self, artifact_id: int, **kwargs) -> Dict[str, Any]:
        """
        Update an artifact.

        Args:
            artifact_id (int): The ID of the artifact.
            **kwargs: Fields to update.

        Returns:
            Dict[str, Any]: The updated artifact data.
        """
        return self.client.post(f"{self.endpoint}/{artifact_id}", json=kwargs)

    def delete(self, artifact_id: int) -> Dict[str, Any]:
        """
        Delete an artifact.

        Args:
            artifact_id (int): The ID of the artifact.

        Returns:
            Dict[str, Any]: The response from the delete operation.
        """
        return self.client.delete(f"{self.endpoint}/{artifact_id}")

    def create_bulk(self, artifacts: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Create multiple artifacts at once.

        Args:
            artifacts (List[Dict]): List of artifact dictionaries with container_id, cef, etc.

        Returns:
            Dict[str, Any]: The response with created artifact IDs.
        """
        results = []
        for artifact_data in artifacts:
            try:
                result = self.create(**artifact_data)
                results.append({'success': True, 'data': result})
            except Exception as e:
                results.append({'success': False, 'error': str(e), 'data': artifact_data})
        
        return {
            'total': len(artifacts),
            'successful': sum(1 for r in results if r['success']),
            'failed': sum(1 for r in results if not r['success']),
            'results': results
        }

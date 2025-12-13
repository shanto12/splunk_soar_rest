from typing import Dict, Any, Optional


class PlaybookEndpoint:
    def __init__(self, client):
        self.client = client
        self.endpoint = "/rest/playbook_run"

    def run(
        self,
        container_id: int,
        playbook_id: Optional[int] = None,
        playbook_name: Optional[str] = None,
        **kwargs,
    ) -> Dict[str, Any]:
        """
        Run a playbook on a container.

        Args:
            container_id (int): The ID of the container to run the playbook on.
            playbook_id (int, optional): The ID of the playbook to run.
            playbook_name (str, optional): The name of the playbook to run.
            **kwargs: Additional parameters for the playbook run.

        Returns:
            Dict[str, Any]: The playbook run response.
        """
        data = {"container_id": container_id, **kwargs}

        if playbook_id:
            data["playbook_id"] = playbook_id
        elif playbook_name:
            data["playbook"] = playbook_name
        else:
            raise ValueError("Either playbook_id or playbook_name must be provided.")

        return self.client.post(self.endpoint, json=data)

    def list(self, **kwargs) -> Dict[str, Any]:
        """
        List playbook runs with optional filtering.

        Args:
            **kwargs: Query parameters for filtering.

        Returns:
            Dict[str, Any]: The list of playbook runs.
        """
        return self.client.get(self.endpoint, params=kwargs)

    def get(self, playbook_run_id: int) -> Dict[str, Any]:
        """
        Get a playbook run by ID.

        Args:
            playbook_run_id (int): The ID of the playbook run.

        Returns:
            Dict[str, Any]: The playbook run data.
        """
        return self.client.get(f"{self.endpoint}/{playbook_run_id}")

    def list_playbooks(self) -> Dict[str, Any]:
        """
        List all available playbooks.

        Returns:
            Dict[str, Any]: The list of playbooks.
        """
        return self.client.get("/rest/playbook")

    def export_playbook(self, playbook_id: int, save_to_file: str = None):
        """
        Export a playbook.

        Args:
            playbook_id (int): The ID of the playbook to export.
            save_to_file (str, optional): If provided, saves the exported playbook to this file path.

        Returns:
            bytes or Dict[str, Any]: The exported playbook data (TGZ binary format) or success message if saved to file.

        Note:
            The export returns a .tgz file (binary). Use save_to_file to save directly to disk,
            or handle the binary response yourself.
        """
        url = f"{self.client.base_url}/rest/playbook/{playbook_id}/export"
        response = self.client.session.get(url, timeout=self.client.timeout)
        response.raise_for_status()

        if save_to_file:
            with open(save_to_file, "wb") as f:
                f.write(response.content)
            return {
                "success": True,
                "message": f"Playbook exported to {save_to_file}",
                "size": len(response.content),
            }

        return response.content

    def import_playbook(
        self, playbook_data: Dict[str, Any], **kwargs
    ) -> Dict[str, Any]:
        """
        Import a playbook.

        Args:
            playbook_data (Dict[str, Any]): The playbook data to import (typically from export).
            **kwargs: Additional parameters (e.g., scm, repo, force).

        Returns:
            Dict[str, Any]: The import response with playbook details.
        """
        return self.client.post(
            "/rest/import_playbook", json=playbook_data, params=kwargs
        )

    def list_runs_by_container(self, container_id: int, **kwargs) -> Dict[str, Any]:
        """
        List all playbook runs for a specific container.

        Args:
            container_id (int): The ID of the container.
            **kwargs: Additional query parameters.

        Returns:
            Dict[str, Any]: List of playbook runs for the container.
        """
        return self.list(_filter_container=container_id, **kwargs)

    def get_playbook_details(self, playbook_id: int) -> Dict[str, Any]:
        """
        Get detailed information about a playbook including its structure.

        Args:
            playbook_id (int): The ID of the playbook.

        Returns:
            Dict[str, Any]: Playbook details including metadata and structure.
        """
        return self.client.get(f"/rest/playbook/{playbook_id}")

    def get_playbook_python_source(self, playbook_id: int) -> str:
        """
        Get the Python source code representation of a playbook.

        Args:
            playbook_id (int): The ID of the playbook.

        Returns:
            str: The playbook's Python source code or structure.

        Note:
            This retrieves the playbook definition. The actual Python code is generated
            at runtime from the playbook's JSON structure.
        """
        playbook_details = self.get_playbook_details(playbook_id)

        # The playbook structure contains the logic
        # You can also export and extract if needed
        return playbook_details

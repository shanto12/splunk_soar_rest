from typing import Dict, Any, List, Optional


class ActionEndpoint:
    def __init__(self, client):
        self.client = client
        self.endpoint = "/rest/action_run"

    def run(
        self,
        action: str,
        parameters: Dict[str, Any],
        container_id: Optional[int] = None,
        **kwargs,
    ) -> Dict[str, Any]:
        """
        Run an action.

        Args:
            action (str): The action to run (e.g., 'ip reputation').
            parameters (Dict[str, Any]): The parameters for the action.
            container_id (int, optional): The ID of the container to associate with the action.
            **kwargs: Additional parameters for the action run.

        Returns:
            Dict[str, Any]: The action run response.
        """
        data = {"action": action, "parameters": parameters, **kwargs}

        if container_id:
            data["container_id"] = container_id

        return self.client.post(self.endpoint, json=data)

    def get(self, action_run_id: int) -> Dict[str, Any]:
        """
        Get an action run by ID.

        Args:
            action_run_id (int): The ID of the action run.

        Returns:
            Dict[str, Any]: The action run data.
        """
        return self.client.get(f"{self.endpoint}/{action_run_id}")

    def list(self, **kwargs) -> Dict[str, Any]:
        """
        List action runs with optional filtering.

        Args:
            **kwargs: Query parameters for filtering.

        Returns:
            Dict[str, Any]: The list of action runs.
        """
        return self.client.get(self.endpoint, params=kwargs)

    def list_apps(self) -> Dict[str, Any]:
        """
        List all available apps.

        Returns:
            Dict[str, Any]: The list of apps.
        """
        return self.client.get("/rest/app")

    def get_action_results(self, action_run_id: int) -> Dict[str, Any]:
        """
        Get the results of a specific action run.

        Args:
            action_run_id (int): The ID of the action run.

        Returns:
            Dict[str, Any]: The action run results including status and output.
        """
        return self.client.get(f"/rest/action_run/{action_run_id}")

    def get_app_runs(self, action_run_id: int) -> Dict[str, Any]:
        """
        Get all app runs associated with an action run.

        Args:
            action_run_id (int): The ID of the action run.

        Returns:
            Dict[str, Any]: List of app runs and their results.
        """
        return self.client.get(f"/rest/action_run/{action_run_id}/app_runs")

    def get_app_run_result(self, action_run_id: int, app_run_id: int) -> Dict[str, Any]:
        """
        Get the detailed results of a single app run.

        Args:
            action_run_id (int): The ID of the action run.
            app_run_id (int): The ID of the specific app run.

        Returns:
            Dict[str, Any]: Detailed results of the app run.
        """
        return self.client.get(
            f"/rest/action_run/{action_run_id}/app_runs/{app_run_id}"
        )

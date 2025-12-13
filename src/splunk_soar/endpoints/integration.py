from typing import Dict, Any, List, Optional

# Phase 6: Integration Endpoints


class AppEndpoint:
    """Enhanced endpoint for app management."""

    def __init__(self, client):
        self.client = client
        self.endpoint = "/rest/app"

    def get(self, app_id: int) -> Dict[str, Any]:
        return self.client.get(f"{self.endpoint}/{app_id}")

    def list(self, **kwargs) -> Dict[str, Any]:
        return self.client.get(self.endpoint, params=kwargs)

    def install(self, app_file_path: str, **kwargs) -> Dict[str, Any]:
        return self.client.post(
            f"{self.endpoint}/install", json={"file": app_file_path, **kwargs}
        )

    def uninstall(self, app_id: int) -> Dict[str, Any]:
        return self.client.delete(f"{self.endpoint}/{app_id}")

    def update(self, app_id: int, **kwargs) -> Dict[str, Any]:
        return self.client.post(f"{self.endpoint}/{app_id}", json=kwargs)

    def get_app_status(self, app_id: int = None) -> Dict[str, Any]:
        """
        Get app status information.

        Args:
            app_id (int, optional): The ID of a specific app. If not provided, returns status for all apps.

        Returns:
            Dict[str, Any]: App status information.
        """
        if app_id:
            return self.client.get(f"/rest/app_status/{app_id}")
        return self.client.get("/rest/app_status")


class CEFEndpoint:
    """Endpoint for Common Event Format operations."""

    def __init__(self, client):
        self.client = client
        self.cef_endpoint = "/rest/cef"

    def list_cef_fields(self, **kwargs) -> Dict[str, Any]:
        return self.client.get(self.cef_endpoint, params=kwargs)


class CustomFunctionEndpoint:
    """Endpoint for custom playbook functions."""

    def __init__(self, client):
        self.client = client
        self.endpoint = "/rest/custom_function"

    def create(self, name: str, code: str, **kwargs) -> Dict[str, Any]:
        return self.client.post(
            self.endpoint, json={"name": name, "code": code, **kwargs}
        )

    def get(self, function_id: int) -> Dict[str, Any]:
        return self.client.get(f"{self.endpoint}/{function_id}")

    def list(self, **kwargs) -> Dict[str, Any]:
        return self.client.get(self.endpoint, params=kwargs)

    def update(self, function_id: int, **kwargs) -> Dict[str, Any]:
        return self.client.post(f"{self.endpoint}/{function_id}", json=kwargs)

    def delete(self, function_id: int) -> Dict[str, Any]:
        return self.client.delete(f"{self.endpoint}/{function_id}")

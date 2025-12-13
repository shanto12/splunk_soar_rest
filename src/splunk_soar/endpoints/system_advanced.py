from typing import Dict, Any, List, Optional

# Phase 7: System Endpoints


class ClusteringEndpoint:
    """Endpoint for cluster node management."""

    def __init__(self, client):
        self.client = client
        self.endpoint = "/rest/cluster_node"

    def list_nodes(self, **kwargs) -> Dict[str, Any]:
        return self.client.get(self.endpoint, params=kwargs)

    def get_node(self, node_id: int) -> Dict[str, Any]:
        return self.client.get(f"{self.endpoint}/{node_id}")


class FeatureFlagEndpoint:
    """Endpoint for feature flags."""

    def __init__(self, client):
        self.client = client
        self.endpoint = "/rest/feature_flag"

    def list(self, **kwargs) -> Dict[str, Any]:
        return self.client.get(self.endpoint, params=kwargs)

    def get(self, flag_id: int) -> Dict[str, Any]:
        return self.client.get(f"{self.endpoint}/{flag_id}")


class TenantEndpoint:
    """Endpoint for multi-tenancy management."""

    def __init__(self, client):
        self.client = client
        self.endpoint = "/rest/tenant"

    def create(self, name: str, **kwargs) -> Dict[str, Any]:
        return self.client.post(self.endpoint, json={"name": name, **kwargs})

    def get(self, tenant_id: int) -> Dict[str, Any]:
        return self.client.get(f"{self.endpoint}/{tenant_id}")

    def list(self, **kwargs) -> Dict[str, Any]:
        return self.client.get(self.endpoint, params=kwargs)

    def update(self, tenant_id: int, **kwargs) -> Dict[str, Any]:
        return self.client.post(f"{self.endpoint}/{tenant_id}", json=kwargs)

    def delete(self, tenant_id: int) -> Dict[str, Any]:
        return self.client.delete(f"{self.endpoint}/{tenant_id}")


class NotificationEndpoint:
    """Endpoint for system notifications."""

    def __init__(self, client):
        self.client = client
        self.endpoint = "/rest/notification"

    def create(self, message: str, user_id: int, **kwargs) -> Dict[str, Any]:
        return self.client.post(
            self.endpoint, json={"message": message, "user_id": user_id, **kwargs}
        )

    def get(self, notification_id: int) -> Dict[str, Any]:
        return self.client.get(f"{self.endpoint}/{notification_id}")

    def list(self, **kwargs) -> Dict[str, Any]:
        return self.client.get(self.endpoint, params=kwargs)

    def mark_read(self, notification_id: int) -> Dict[str, Any]:
        return self.client.post(
            f"{self.endpoint}/{notification_id}", json={"read": True}
        )


class SeverityEndpoint:
    """Endpoint for severity level management."""

    def __init__(self, client):
        self.client = client
        self.endpoint = "/rest/severity"

    def list(self, **kwargs) -> Dict[str, Any]:
        return self.client.get(self.endpoint, params=kwargs)

    def get(self, severity_id: int) -> Dict[str, Any]:
        return self.client.get(f"{self.endpoint}/{severity_id}")


class SCMEndpoint:
    """Endpoint for source control management."""

    def __init__(self, client):
        self.client = client
        self.endpoint = "/rest/scm"

    def list_repositories(self, **kwargs) -> Dict[str, Any]:
        return self.client.get(self.endpoint, params=kwargs)

    def get_repository(self, repo_id: int) -> Dict[str, Any]:
        return self.client.get(f"{self.endpoint}/{repo_id}")

    def sync(self, repo_id: int) -> Dict[str, Any]:
        return self.client.post(f"{self.endpoint}/{repo_id}/sync", json={})


class StatusEndpoint:
    """Endpoint for container status management."""

    def __init__(self, client):
        self.client = client
        self.endpoint = "/rest/container_status"

    def list(self, **kwargs) -> Dict[str, Any]:
        return self.client.get(self.endpoint, params=kwargs)

    def get(self, status_id: int) -> Dict[str, Any]:
        return self.client.get(f"{self.endpoint}/{status_id}")


class WarmStandbyEndpoint:
    """Endpoint for warm standby/high availability."""

    def __init__(self, client):
        self.client = client
        self.endpoint = "/rest/warm_standby"

    def get_status(self) -> Dict[str, Any]:
        return self.client.get(self.endpoint)

    def promote(self) -> Dict[str, Any]:
        return self.client.post(f"{self.endpoint}/promote", json={})

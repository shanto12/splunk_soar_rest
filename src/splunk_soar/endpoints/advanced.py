from typing import Dict, Any, List, Optional

# Phase 5: Advanced Features Endpoints


class AggregationEndpoint:
    """Endpoint for aggregation rules."""

    def __init__(self, client):
        self.client = client
        self.endpoint = "/rest/aggregation_rule"

    def create(
        self, name: str, rule_config: Dict[str, Any], **kwargs
    ) -> Dict[str, Any]:
        return self.client.post(
            self.endpoint, json={"name": name, "rule_config": rule_config, **kwargs}
        )

    def get(self, rule_id: int) -> Dict[str, Any]:
        return self.client.get(f"{self.endpoint}/{rule_id}")

    def list(self, **kwargs) -> Dict[str, Any]:
        return self.client.get(self.endpoint, params=kwargs)

    def update(self, rule_id: int, **kwargs) -> Dict[str, Any]:
        return self.client.post(f"{self.endpoint}/{rule_id}", json=kwargs)

    def delete(self, rule_id: int) -> Dict[str, Any]:
        return self.client.delete(f"{self.endpoint}/{rule_id}")


class ApprovalEndpoint:
    """Endpoint for approval workflows."""

    def __init__(self, client):
        self.client = client
        self.endpoint = "/rest/approval"

    def create(
        self, container_id: int, approver_id: int, message: str = "", **kwargs
    ) -> Dict[str, Any]:
        return self.client.post(
            self.endpoint,
            json={
                "container_id": container_id,
                "approver": approver_id,
                "message": message,
                **kwargs,
            },
        )

    def get(self, approval_id: int) -> Dict[str, Any]:
        return self.client.get(f"{self.endpoint}/{approval_id}")

    def list(self, **kwargs) -> Dict[str, Any]:
        return self.client.get(self.endpoint, params=kwargs)

    def approve(self, approval_id: int, **kwargs) -> Dict[str, Any]:
        return self.client.post(
            f"{self.endpoint}/{approval_id}", json={"status": "approved", **kwargs}
        )

    def reject(self, approval_id: int, **kwargs) -> Dict[str, Any]:
        return self.client.post(
            f"{self.endpoint}/{approval_id}", json={"status": "rejected", **kwargs}
        )


class IndicatorEndpoint:
    """Endpoint for threat indicators."""

    def __init__(self, client):
        self.client = client
        self.endpoint = "/rest/indicator"

    def create(self, value: str, indicator_type: str, **kwargs) -> Dict[str, Any]:
        return self.client.post(
            self.endpoint, json={"value": value, "type": indicator_type, **kwargs}
        )

    def get(self, indicator_id: int) -> Dict[str, Any]:
        return self.client.get(f"{self.endpoint}/{indicator_id}")

    def list(self, **kwargs) -> Dict[str, Any]:
        return self.client.get(self.endpoint, params=kwargs)

    def update(self, indicator_id: int, **kwargs) -> Dict[str, Any]:
        return self.client.post(f"{self.endpoint}/{indicator_id}", json=kwargs)

    def delete(self, indicator_id: int) -> Dict[str, Any]:
        return self.client.delete(f"{self.endpoint}/{indicator_id}")


class EvidenceEndpoint:
    """Endpoint for evidence management."""

    def __init__(self, client):
        self.client = client
        self.endpoint = "/rest/evidence"

    def create(
        self, container_id: int, evidence_data: Dict[str, Any], **kwargs
    ) -> Dict[str, Any]:
        return self.client.post(
            self.endpoint,
            json={"container_id": container_id, "evidence": evidence_data, **kwargs},
        )

    def get(self, evidence_id: int) -> Dict[str, Any]:
        return self.client.get(f"{self.endpoint}/{evidence_id}")

    def list(self, **kwargs) -> Dict[str, Any]:
        return self.client.get(self.endpoint, params=kwargs)

    def delete(self, evidence_id: int) -> Dict[str, Any]:
        return self.client.delete(f"{self.endpoint}/{evidence_id}")


class SearchEndpoint:
    """Endpoint for search functionality."""

    def __init__(self, client):
        self.client = client
        self.endpoint = "/rest/search"

    def search(self, query: str, object_type: str = None, **kwargs) -> Dict[str, Any]:
        params = {"query": query, **kwargs}
        if object_type:
            params["object_type"] = object_type
        return self.client.get(self.endpoint, params=params)

    def search_containers(self, query: str, **kwargs) -> Dict[str, Any]:
        return self.search(query, object_type="container", **kwargs)

    def search_artifacts(self, query: str, **kwargs) -> Dict[str, Any]:
        return self.search(query, object_type="artifact", **kwargs)

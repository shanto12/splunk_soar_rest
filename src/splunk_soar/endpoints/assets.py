from typing import Dict, Any, List, Optional


class AssetEndpoint:
    """
    Endpoint for managing assets (integration configurations).
    Assets represent configured instances of apps.
    """

    def __init__(self, client):
        self.client = client
        self.endpoint = "/rest/asset"

    def create(
        self, name: str, product_name: str, configuration: Dict[str, Any], **kwargs
    ) -> Dict[str, Any]:
        """
        Create a new asset.

        Args:
            name (str): The name of the asset.
            product_name (str): The product/app name.
            configuration (Dict): Asset configuration parameters.
            **kwargs: Additional fields for the asset.

        Returns:
            Dict[str, Any]: The created asset data.
        """
        data = {
            "name": name,
            "product_name": product_name,
            "configuration": configuration,
            **kwargs,
        }
        return self.client.post(self.endpoint, json=data)

    def get(self, asset_id: int) -> Dict[str, Any]:
        """
        Get an asset by ID.

        Args:
            asset_id (int): The ID of the asset.

        Returns:
            Dict[str, Any]: The asset data.
        """
        return self.client.get(f"{self.endpoint}/{asset_id}")

    def list(self, **kwargs) -> Dict[str, Any]:
        """
        List assets with optional filtering.

        Args:
            **kwargs: Query parameters for filtering.

        Returns:
            Dict[str, Any]: The list of assets.
        """
        return self.client.get(self.endpoint, params=kwargs)

    def list_by_product(self, product_name: str) -> Dict[str, Any]:
        """
        List assets for a specific product.

        Args:
            product_name (str): The product/app name.

        Returns:
            Dict[str, Any]: The list of assets for the product.
        """
        return self.list(_filter_product_name=f'"{product_name}"')

    def update(self, asset_id: int, **kwargs) -> Dict[str, Any]:
        """
        Update an asset.

        Args:
            asset_id (int): The ID of the asset.
            **kwargs: Fields to update.

        Returns:
            Dict[str, Any]: The updated asset data.
        """
        return self.client.post(f"{self.endpoint}/{asset_id}", json=kwargs)

    def delete(self, asset_id: int) -> Dict[str, Any]:
        """
        Delete an asset.

        Args:
            asset_id (int): The ID of the asset.

        Returns:
            Dict[str, Any]: The response from the delete operation.
        """
        return self.client.delete(f"{self.endpoint}/{asset_id}")

    def test_connectivity(self, asset_id: int) -> Dict[str, Any]:
        """
        Test connectivity for an asset.

        Args:
            asset_id (int): The ID of the asset.

        Returns:
            Dict[str, Any]: The test connectivity result.
        """
        # This typically uses the action_run endpoint
        return self.client.post(f"/rest/app_run/{asset_id}/test_connectivity", json={})

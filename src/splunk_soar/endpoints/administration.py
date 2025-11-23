from typing import Dict, Any, List, Optional

class AdministrationEndpoint:
    """
    Endpoint for administration operations (licensing, system configuration).
    """
    
    def __init__(self, client):
        self.client = client
        self.license_endpoint = '/rest/license'
        self.indicator_filter_endpoint = '/rest/indicator_cef_filter'

    # License Operations
    def get_license(self) -> Dict[str, Any]:
        """
        Get current license information.

        Returns:
            Dict[str, Any]: License data.
        """
        return self.client.get(self.license_endpoint)

    def update_license(self, license_data: str) -> Dict[str, Any]:
        """
        Update the license.

        Args:
            license_data (str): The new license data.

        Returns:
            Dict[str, Any]: The response.
        """
        return self.client.post(self.license_endpoint, json={'license': license_data})

    # Indicator CEF Filter Operations
    def list_indicator_filters(self, **kwargs) -> Dict[str, Any]:
        """
        List indicator CEF filters.

        Args:
            **kwargs: Query parameters for filtering.

        Returns:
            Dict[str, Any]: The list of indicator filters.
        """
        return self.client.get(self.indicator_filter_endpoint, params=kwargs)

    def create_indicator_filter(self, name: str, cef_field: str, filter_type: str, **kwargs) -> Dict[str, Any]:
        """
        Create an indicator CEF filter.

        Args:
            name (str): The name of the filter.
            cef_field (str): The CEF field to filter.
            filter_type (str): The type of filter.
            **kwargs: Additional fields.

        Returns:
            Dict[str, Any]: The created filter data.
        """
        data = {
            'name': name,
            'cef_field': cef_field,
            'type': filter_type,
            **kwargs
        }
        return self.client.post(self.indicator_filter_endpoint, json=data)

    def get_indicator_filter(self, filter_id: int) -> Dict[str, Any]:
        """
        Get an indicator filter by ID.

        Args:
            filter_id (int): The ID of the filter.

        Returns:
            Dict[str, Any]: The filter data.
        """
        return self.client.get(f"{self.indicator_filter_endpoint}/{filter_id}")

    def update_indicator_filter(self, filter_id: int, **kwargs) -> Dict[str, Any]:
        """
        Update an indicator filter.

        Args:
            filter_id (int): The ID of the filter.
            **kwargs: Fields to update.

        Returns:
            Dict[str, Any]: The updated filter data.
        """
        return self.client.post(f"{self.indicator_filter_endpoint}/{filter_id}", json=kwargs)

    def delete_indicator_filter(self, filter_id: int) -> Dict[str, Any]:
        """
        Delete an indicator filter.

        Args:
            filter_id (int): The ID of the filter.

        Returns:
            Dict[str, Any]: The response from the delete operation.
        """
        return self.client.delete(f"{self.indicator_filter_endpoint}/{filter_id}")

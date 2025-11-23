from typing import Dict, Any, List, Optional

class SystemEndpoint:
    """
    Endpoint for system settings and configuration.
    """
    
    def __init__(self, client):
        self.client = client
        self.settings_endpoint = '/rest/system_settings'
        self.status_endpoint = '/rest/system_info'

    # System Settings Operations
    def get_settings(self) -> Dict[str, Any]:
        """
        Get current system settings.

        Returns:
            Dict[str, Any]: System settings data.
        """
        return self.client.get(self.settings_endpoint)

    def update_settings(self, **kwargs) -> Dict[str, Any]:
        """
        Update system settings.

        Args:
            **kwargs: Settings to update.

        Returns:
            Dict[str, Any]: The updated settings data.
        """
        return self.client.post(self.settings_endpoint, json=kwargs)

    # System Info Operations
    def get_info(self) -> Dict[str, Any]:
        """
        Get system information.

        Returns:
            Dict[str, Any]: System information.
        """
        return self.client.get(self.status_endpoint)

    def get_version(self) -> Dict[str, Any]:
        """
        Get SOAR version information.

        Returns:
            Dict[str, Any]: Version information.
        """
        info = self.get_info()
        return {
            'version': info.get('version'),
            'build': info.get('build'),
            'product': info.get('product_name')
        }


class UserSettingsEndpoint:
    """
    Endpoint for user-specific settings and preferences.
    """
    
    def __init__(self, client):
        self.client = client
        self.endpoint = '/rest/user_settings'

    def get(self, user_id: int) -> Dict[str, Any]:
        """
        Get user settings.

        Args:
            user_id (int): The ID of the user.

        Returns:
            Dict[str, Any]: User settings data.
        """
        return self.client.get(f"{self.endpoint}/{user_id}")

    def update(self, user_id: int, **kwargs) -> Dict[str, Any]:
        """
        Update user settings.

        Args:
            user_id (int): The ID of the user.
            **kwargs: Settings to update.

        Returns:
            Dict[str, Any]: The updated settings data.
        """
        return self.client.post(f"{self.endpoint}/{user_id}", json=kwargs)

    def get_current_user_settings(self) -> Dict[str, Any]:
        """
        Get settings for the currently authenticated user.

        Returns:
            Dict[str, Any]: Current user settings data.
        """
        return self.client.get(self.endpoint)

    def update_current_user_settings(self, **kwargs) -> Dict[str, Any]:
        """
        Update settings for the currently authenticated user.

        Args:
            **kwargs: Settings to update.

        Returns:
            Dict[str, Any]: The updated settings data.
        """
        return self.client.post(self.endpoint, json=kwargs)

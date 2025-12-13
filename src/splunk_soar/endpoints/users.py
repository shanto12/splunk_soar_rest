from typing import Dict, Any, List, Optional


class UserEndpoint:
    """
    Endpoint for managing users (ph_user).
    """

    def __init__(self, client):
        self.client = client
        self.endpoint = "/rest/ph_user"

    def create(
        self,
        username: str,
        password: str,
        email: str,
        first_name: str = "",
        last_name: str = "",
        **kwargs,
    ) -> Dict[str, Any]:
        """
        Create a new user.

        Args:
            username (str): The username.
            password (str): The password.
            email (str): The email address.
            first_name (str): The first name.
            last_name (str): The last name.
            **kwargs: Additional fields (e.g., roles, type).

        Returns:
            Dict[str, Any]: The created user data.
        """
        data = {
            "username": username,
            "password": password,
            "email": email,
            "first_name": first_name,
            "last_name": last_name,
            **kwargs,
        }
        return self.client.post(self.endpoint, json=data)

    def create_automation_user(
        self, username: str, allowed_ips: List[str] = None, **kwargs
    ) -> Dict[str, Any]:
        """
        Create an automation user (for API access).

        Args:
            username (str): The username.
            allowed_ips (List[str], optional): List of allowed IP addresses.
            **kwargs: Additional fields.

        Returns:
            Dict[str, Any]: The created automation user data with token.
        """
        data = {"username": username, "type": "automation", **kwargs}
        if allowed_ips:
            data["allowed_ips"] = allowed_ips
        return self.client.post(self.endpoint, json=data)

    def get(self, user_id: int) -> Dict[str, Any]:
        """
        Get a user by ID.

        Args:
            user_id (int): The ID of the user.

        Returns:
            Dict[str, Any]: The user data.
        """
        return self.client.get(f"{self.endpoint}/{user_id}")

    def get_by_username(self, username: str) -> Dict[str, Any]:
        """
        Get a user by username.

        Args:
            username (str): The username.

        Returns:
            Dict[str, Any]: The user data.
        """
        return self.list(_filter_username=f'"{username}"')

    def list(self, **kwargs) -> Dict[str, Any]:
        """
        List users with optional filtering.

        Args:
            **kwargs: Query parameters for filtering.

        Returns:
            Dict[str, Any]: The list of users.
        """
        return self.client.get(self.endpoint, params=kwargs)

    def update(self, user_id: int, **kwargs) -> Dict[str, Any]:
        """
        Update a user.

        Args:
            user_id (int): The ID of the user.
            **kwargs: Fields to update.

        Returns:
            Dict[str, Any]: The updated user data.
        """
        return self.client.post(f"{self.endpoint}/{user_id}", json=kwargs)

    def change_password(self, user_id: int, new_password: str) -> Dict[str, Any]:
        """
        Change a user's password.

        Args:
            user_id (int): The ID of the user.
            new_password (str): The new password.

        Returns:
            Dict[str, Any]: The response.
        """
        return self.update(user_id, password=new_password)

    def delete(self, user_id: int) -> Dict[str, Any]:
        """
        Delete a user.

        Args:
            user_id (int): The ID of the user.

        Returns:
            Dict[str, Any]: The response from the delete operation.
        """
        return self.client.delete(f"{self.endpoint}/{user_id}")

    def regenerate_token(self, user_id: int) -> Dict[str, Any]:
        """
        Regenerate the authorization token for an automation user.

        Args:
            user_id (int): The ID of the automation user.

        Returns:
            Dict[str, Any]: The new token data.
        """
        return self.client.post(f"{self.endpoint}/{user_id}/regenerate_token", json={})

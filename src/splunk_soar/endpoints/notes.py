from typing import Dict, Any, List, Optional


class NoteEndpoint:
    """
    Endpoint for managing notes on containers and tasks.
    Notes are used to document activities and information.
    """

    def __init__(self, client):
        self.client = client
        self.endpoint = "/rest/note"

    def create(
        self,
        container_id: int,
        title: str,
        content: str,
        note_format: str = "markdown",
        note_type: str = "general",
        **kwargs,
    ) -> Dict[str, Any]:
        """
        Create a new note on a container.

        Args:
            container_id (int): The ID of the container.
            title (str): The title of the note.
            content (str): The content of the note.
            note_format (str): Format of the note ('html' or 'markdown'). Defaults to 'markdown'.
            note_type (str): Type of note ('general' or 'task'). Defaults to 'general'.
            **kwargs: Additional fields for the note (e.g., phase_id, task_id).

        Returns:
            Dict[str, Any]: The created note data.
        """
        data = {
            "container_id": container_id,
            "title": title,
            "content": content,
            "note_format": note_format,
            "note_type": note_type,
            **kwargs,
        }
        return self.client.post(self.endpoint, json=data)

    def create_task_note(
        self, container_id: int, task_id: int, title: str, content: str, **kwargs
    ) -> Dict[str, Any]:
        """
        Create a note on a specific task.

        Args:
            container_id (int): The ID of the container.
            task_id (int): The ID of the task.
            title (str): The title of the note.
            content (str): The content of the note.
            **kwargs: Additional fields for the note.

        Returns:
            Dict[str, Any]: The created note data.
        """
        return self.create(
            container_id=container_id,
            title=title,
            content=content,
            task_id=task_id,
            **kwargs,
        )

    def get(self, note_id: int) -> Dict[str, Any]:
        """
        Get a note by ID.

        Args:
            note_id (int): The ID of the note.

        Returns:
            Dict[str, Any]: The note data.
        """
        return self.client.get(f"{self.endpoint}/{note_id}")

    def list(self, **kwargs) -> Dict[str, Any]:
        """
        List notes with optional filtering.

        Args:
            **kwargs: Query parameters for filtering (e.g., _filter_container_id=123).

        Returns:
            Dict[str, Any]: The list of notes.
        """
        return self.client.get(self.endpoint, params=kwargs)

    def list_by_container(self, container_id: int) -> Dict[str, Any]:
        """
        List all notes for a specific container.

        Args:
            container_id (int): The ID of the container.

        Returns:
            Dict[str, Any]: The list of notes for the container.
        """
        return self.list(_filter_container_id=container_id)

    def update(self, note_id: int, **kwargs) -> Dict[str, Any]:
        """
        Update a note.

        Args:
            note_id (int): The ID of the note.
            **kwargs: Fields to update (e.g., title, content).

        Returns:
            Dict[str, Any]: The updated note data.
        """
        return self.client.post(f"{self.endpoint}/{note_id}", json=kwargs)

    def delete(self, note_id: int) -> Dict[str, Any]:
        """
        Delete a note.

        Args:
            note_id (int): The ID of the note.

        Returns:
            Dict[str, Any]: The response from the delete operation.
        """
        return self.client.delete(f"{self.endpoint}/{note_id}")

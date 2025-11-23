from typing import Dict, Any, List, Optional

class WorkbookEndpoint:
    """
    Endpoint for managing workbooks and workbook templates.
    Workbooks are response plans linked to containers.
    """
    
    def __init__(self, client):
        self.client = client
        # Note: /rest/workbook and /rest/workflow are aliases
        self.workbook_endpoint = '/rest/workflow'
        self.template_endpoint = '/rest/workbook_template'
        self.phase_endpoint = '/rest/workbook_phase'
        self.task_endpoint = '/rest/workbook_task'

    # Workbook Template Operations
    def create_template(self, name: str, phases: List[Dict[str, Any]], is_default: bool = False, **kwargs) -> Dict[str, Any]:
        """
        Create a new workbook template.

        Args:
            name (str): The name of the template.
            phases (List[Dict]): List of phase definitions.
            is_default (bool): Whether this is the default case workbook.
            **kwargs: Additional fields for the template.

        Returns:
            Dict[str, Any]: The created template data.
        """
        data = {
            'name': name,
            'phases': phases,
            'is_default_case_template': is_default,
            **kwargs
        }
        return self.client.post(self.template_endpoint, json=data)

    def get_template(self, template_id: int) -> Dict[str, Any]:
        """
        Get a workbook template by ID.

        Args:
            template_id (int): The ID of the template.

        Returns:
            Dict[str, Any]: The template data.
        """
        return self.client.get(f"{self.template_endpoint}/{template_id}")

    def list_templates(self, **kwargs) -> Dict[str, Any]:
        """
        List workbook templates.

        Args:
            **kwargs: Query parameters for filtering.

        Returns:
            Dict[str, Any]: The list of templates.
        """
        return self.client.get(self.template_endpoint, params=kwargs)

    def update_template(self, template_id: int, **kwargs) -> Dict[str, Any]:
        """
        Update a workbook template.

        Args:
            template_id (int): The ID of the template.
            **kwargs: Fields to update.

        Returns:
            Dict[str, Any]: The updated template data.
        """
        return self.client.post(f"{self.template_endpoint}/{template_id}", json=kwargs)

    def delete_template(self, template_id: int) -> Dict[str, Any]:
        """
        Delete a workbook template.

        Args:
            template_id (int): The ID of the template.

        Returns:
            Dict[str, Any]: The response from the delete operation.
        """
        return self.client.delete(f"{self.template_endpoint}/{template_id}")

    # Workbook Operations
    def create(self, container_id: int, template_id: Optional[int] = None, **kwargs) -> Dict[str, Any]:
        """
        Create a workbook for a container.

        Args:
            container_id (int): The ID of the container.
            template_id (int, optional): The template to use.
            **kwargs: Additional fields for the workbook.

        Returns:
            Dict[str, Any]: The created workbook data.
        """
        data = {
            'container_id': container_id,
            **kwargs
        }
        if template_id:
            data['template_id'] = template_id
        return self.client.post(self.workbook_endpoint, json=data)

    def get(self, workbook_id: int) -> Dict[str, Any]:
        """
        Get a workbook by ID.

        Args:
            workbook_id (int): The ID of the workbook.

        Returns:
            Dict[str, Any]: The workbook data.
        """
        return self.client.get(f"{self.workbook_endpoint}/{workbook_id}")

    def list(self, **kwargs) -> Dict[str, Any]:
        """
        List workbooks with optional filtering.

        Args:
            **kwargs: Query parameters for filtering.

        Returns:
            Dict[str, Any]: The list of workbooks.
        """
        return self.client.get(self.workbook_endpoint, params=kwargs)

    def update(self, workbook_id: int, **kwargs) -> Dict[str, Any]:
        """
        Update a workbook.

        Args:
            workbook_id (int): The ID of the workbook.
            **kwargs: Fields to update.

        Returns:
            Dict[str, Any]: The updated workbook data.
        """
        return self.client.post(f"{self.workbook_endpoint}/{workbook_id}", json=kwargs)

    def delete(self, workbook_id: int) -> Dict[str, Any]:
        """
        Delete a workbook.

        Args:
            workbook_id (int): The ID of the workbook.

        Returns:
            Dict[str, Any]: The response from the delete operation.
        """
        return self.client.delete(f"{self.workbook_endpoint}/{workbook_id}")

    # Phase Operations
    def add_phase(self, workbook_id: int, name: str, order: int, **kwargs) -> Dict[str, Any]:
        """
        Add a phase to a workbook.

        Args:
            workbook_id (int): The ID of the workbook.
            name (str): The name of the phase.
            order (int): The order of the phase.
            **kwargs: Additional fields for the phase.

        Returns:
            Dict[str, Any]: The created phase data.
        """
        data = {
            'workbook': workbook_id,
            'name': name,
            'order': order,
            **kwargs
        }
        return self.client.post(self.phase_endpoint, json=data)

    # Task Operations
    def add_task(self, phase_id: int, name: str, order: int, **kwargs) -> Dict[str, Any]:
        """
        Add a task to a workbook phase.

        Args:
            phase_id (int): The ID of the phase.
            name (str): The name of the task.
            order (int): The order of the task.
            **kwargs: Additional fields for the task.

        Returns:
            Dict[str, Any]: The created task data.
        """
        data = {
            'phase': phase_id,
            'name': name,
            'order': order,
            **kwargs
        }
        return self.client.post(self.task_endpoint, json=data)

    def update_task(self, task_id: int, **kwargs) -> Dict[str, Any]:
        """
        Update a workbook task.

        Args:
            task_id (int): The ID of the task.
            **kwargs: Fields to update (e.g., status, owner).

        Returns:
            Dict[str, Any]: The updated task data.
        """
        return self.client.post(f"{self.task_endpoint}/{task_id}", json=kwargs)

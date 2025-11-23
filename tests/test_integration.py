"""
Integration tests for the Splunk SOAR REST Client.

These tests require a live Splunk SOAR instance.
Set the following environment variables before running:
- SOAR_URL: The URL of your SOAR instance
- SOAR_TOKEN: Your automation token (or SOAR_USERNAME and SOAR_PASSWORD)
"""

import os
import pytest
from splunk_soar import SoarClient


@pytest.fixture
def client():
    """Create a SOAR client for testing."""
    url = os.getenv('SOAR_URL')
    token = os.getenv('SOAR_TOKEN')
    username = os.getenv('SOAR_USERNAME')
    password = os.getenv('SOAR_PASSWORD')
    
    if not url:
        pytest.skip("SOAR_URL environment variable not set")
    
    if token:
        return SoarClient(url=url, token=token, verify=False)
    elif username and password:
        return SoarClient(url=url, username=username, password=password, verify=False)
    else:
        pytest.skip("No authentication credentials provided")


def test_create_and_delete_container(client):
    """Test creating and deleting a container."""
    # Create a container
    container = client.containers.create(
        name='Integration Test Container',
        label='events',
        description='Created by integration test'
    )
    
    assert 'id' in container
    container_id = container['id']
    
    # Verify it was created
    retrieved = client.containers.get(container_id)
    assert retrieved['name'] == 'Integration Test Container'
    
    # Delete the container
    result = client.containers.delete(container_id)
    assert result.get('success') or 'id' in result


def test_create_container_with_artifacts(client):
    """Test creating a container and adding artifacts."""
    # Create a container
    container = client.containers.create(
        name='Test Container with Artifacts',
        label='events'
    )
    container_id = container['id']
    
    try:
        # Add an artifact
        artifact = client.artifacts.create(
            container_id=container_id,
            cef={'sourceAddress': '192.168.1.1'},
            name='Test IP',
            label='event'
        )
        
        assert 'id' in artifact
        assert artifact['container_id'] == container_id
        
        # List artifacts for this container
        artifacts = client.artifacts.list(_filter_container_id=container_id)
        assert artifacts.get('count', 0) >= 1
        
    finally:
        # Clean up
        client.containers.delete(container_id)


def test_list_containers(client):
    """Test listing containers."""
    containers = client.containers.list()
    assert 'count' in containers or 'data' in containers


def test_list_playbooks(client):
    """Test listing available playbooks."""
    playbooks = client.playbooks.list_playbooks()
    assert isinstance(playbooks, dict)


def test_list_apps(client):
    """Test listing available apps."""
    apps = client.actions.list_apps()
    assert isinstance(apps, dict)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])

"""
Unit tests for the Splunk SOAR REST Client.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from splunk_soar import SoarClient
from splunk_soar.endpoints.containers import ContainerEndpoint
from splunk_soar.endpoints.artifacts import ArtifactEndpoint


class TestSoarClient:
    """Test the SoarClient class."""
    
    def test_init_with_token(self):
        """Test initialization with token authentication."""
        client = SoarClient(url='https://test.com', token='test-token')
        assert client.base_url == 'https://test.com'
        assert client.session.headers['ph-auth-token'] == 'test-token'
    
    def test_init_with_username_password(self):
        """Test initialization with basic authentication."""
        client = SoarClient(url='https://test.com', username='admin', password='pass')
        assert client.base_url == 'https://test.com'
        assert client.session.auth == ('admin', 'pass')
    
    def test_init_without_credentials(self):
        """Test that initialization fails without credentials."""
        with pytest.raises(ValueError):
            SoarClient(url='https://test.com')
    
    def test_base_url_trailing_slash(self):
        """Test that trailing slash is removed from base URL."""
        client = SoarClient(url='https://test.com/', token='test-token')
        assert client.base_url == 'https://test.com'
    
    @patch('splunk_soar.client.requests.Session.request')
    def test_get_request(self, mock_request):
        """Test GET request."""
        mock_response = Mock()
        mock_response.json.return_value = {'success': True}
        mock_request.return_value = mock_response
        
        client = SoarClient(url='https://test.com', token='test-token')
        result = client.get('/rest/container')
        
        mock_request.assert_called_once()
        assert result == {'success': True}
    
    @patch('splunk_soar.client.requests.Session.request')
    def test_post_request(self, mock_request):
        """Test POST request."""
        mock_response = Mock()
        mock_response.json.return_value = {'id': 1}
        mock_request.return_value = mock_response
        
        client = SoarClient(url='https://test.com', token='test-token')
        result = client.post('/rest/container', json={'name': 'test'})
        
        mock_request.assert_called_once()
        assert result == {'id': 1}
    
    @patch('splunk_soar.client.requests.Session.request')
    def test_error_handling(self, mock_request):
        """Test error handling for failed requests."""
        mock_response = Mock()
        mock_response.raise_for_status.side_effect = Exception('Request failed')
        mock_request.return_value = mock_response
        
        client = SoarClient(url='https://test.com', token='test-token')
        
        with pytest.raises(Exception):
            client.get('/rest/container')


class TestContainerEndpoint:
    """Test the ContainerEndpoint class."""
    
    @patch('splunk_soar.client.requests.Session.request')
    def test_create_container(self, mock_request):
        """Test creating a container."""
        mock_response = Mock()
        mock_response.json.return_value = {'id': 1, 'name': 'Test Container'}
        mock_request.return_value = mock_response
        
        client = SoarClient(url='https://test.com', token='test-token')
        result = client.containers.create(name='Test Container', label='events')
        
        assert result['id'] == 1
        assert result['name'] == 'Test Container'
    
    @patch('splunk_soar.client.requests.Session.request')
    def test_get_container(self, mock_request):
        """Test getting a container by ID."""
        mock_response = Mock()
        mock_response.json.return_value = {'id': 1, 'name': 'Test Container'}
        mock_request.return_value = mock_response
        
        client = SoarClient(url='https://test.com', token='test-token')
        result = client.containers.get(container_id=1)
        
        assert result['id'] == 1
    
    @patch('splunk_soar.client.requests.Session.request')
    def test_list_containers(self, mock_request):
        """Test listing containers."""
        mock_response = Mock()
        mock_response.json.return_value = {'count': 2, 'data': []}
        mock_request.return_value = mock_response
        
        client = SoarClient(url='https://test.com', token='test-token')
        result = client.containers.list()
        
        assert result['count'] == 2
    
    @patch('splunk_soar.client.requests.Session.request')
    def test_update_container(self, mock_request):
        """Test updating a container."""
        mock_response = Mock()
        mock_response.json.return_value = {'success': True}
        mock_request.return_value = mock_response
        
        client = SoarClient(url='https://test.com', token='test-token')
        result = client.containers.update(container_id=1, status='closed')
        
        assert result['success'] is True
    
    @patch('splunk_soar.client.requests.Session.request')
    def test_delete_container(self, mock_request):
        """Test deleting a container."""
        mock_response = Mock()
        mock_response.json.return_value = {'success': True}
        mock_request.return_value = mock_response
        
        client = SoarClient(url='https://test.com', token='test-token')
        result = client.containers.delete(container_id=1)
        
        assert result['success'] is True


class TestArtifactEndpoint:
    """Test the ArtifactEndpoint class."""
    
    @patch('splunk_soar.client.requests.Session.request')
    def test_create_artifact(self, mock_request):
        """Test creating an artifact."""
        mock_response = Mock()
        mock_response.json.return_value = {'id': 1, 'container_id': 1}
        mock_request.return_value = mock_response
        
        client = SoarClient(url='https://test.com', token='test-token')
        result = client.artifacts.create(
            container_id=1,
            cef={'ip': '192.168.1.1'},
            name='Test Artifact'
        )
        
        assert result['id'] == 1
        assert result['container_id'] == 1
    
    @patch('splunk_soar.client.requests.Session.request')
    def test_get_artifact(self, mock_request):
        """Test getting an artifact by ID."""
        mock_response = Mock()
        mock_response.json.return_value = {'id': 1, 'name': 'Test Artifact'}
        mock_request.return_value = mock_response
        
        client = SoarClient(url='https://test.com', token='test-token')
        result = client.artifacts.get(artifact_id=1)
        
        assert result['id'] == 1
    
    @patch('splunk_soar.client.requests.Session.request')
    def test_list_artifacts(self, mock_request):
        """Test listing artifacts."""
        mock_response = Mock()
        mock_response.json.return_value = {'count': 3, 'data': []}
        mock_request.return_value = mock_response
        
        client = SoarClient(url='https://test.com', token='test-token')
        result = client.artifacts.list()
        
        assert result['count'] == 3


if __name__ == '__main__':
    pytest.main([__file__, '-v'])

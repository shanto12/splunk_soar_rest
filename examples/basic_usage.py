"""
Example usage of the Splunk SOAR REST Client.

This script demonstrates how to:
1. Connect to a SOAR instance
2. Create a container
3. Add artifacts to the container
4. List containers
5. Clean up (delete the test container)
"""

from splunk_soar import SoarClient

def main():
    # Configuration - replace with your actual values
    SOAR_URL = 'https://your-soar-instance.com'
    SOAR_TOKEN = 'your-automation-token'  # Or use username/password
    
    # Initialize the client
    client = SoarClient(
        url=SOAR_URL,
        token=SOAR_TOKEN,
        verify=True  # Set to False if using self-signed certificates
    )
    
    print("Connected to Splunk SOAR")
    
    # Create a test container
    print("\n1. Creating a test container...")
    container = client.containers.create(
        name='Test Security Incident',
        label='events',
        description='This is a test container created via the REST API',
        severity='medium',
        sensitivity='amber'
    )
    container_id = container['id']
    print(f"Created container with ID: {container_id}")
    
    # Add artifacts to the container
    print("\n2. Adding artifacts to the container...")
    
    # Artifact 1: IP Address
    artifact1 = client.artifacts.create(
        container_id=container_id,
        cef={
            'sourceAddress': '192.168.1.100',
            'destinationAddress': '10.0.0.50'
        },
        name='Network Connection',
        label='event',
        severity='medium',
        run_automation=False  # Don't run automation yet
    )
    print(f"Created artifact 1 with ID: {artifact1['id']}")
    
    # Artifact 2: Domain
    artifact2 = client.artifacts.create(
        container_id=container_id,
        cef={
            'requestURL': 'http://malicious-domain.com',
            'destinationDnsDomain': 'malicious-domain.com'
        },
        name='Suspicious Domain',
        label='event',
        severity='high',
        run_automation=True  # Run automation after this artifact
    )
    print(f"Created artifact 2 with ID: {artifact2['id']}")
    
    # List all containers
    print("\n3. Listing all containers...")
    containers = client.containers.list()
    print(f"Total containers: {containers.get('count', 'unknown')}")
    
    # Get the specific container we created
    print("\n4. Retrieving the created container...")
    retrieved_container = client.containers.get(container_id)
    print(f"Container name: {retrieved_container.get('name')}")
    print(f"Container status: {retrieved_container.get('status')}")
    
    # List artifacts for this container
    print("\n5. Listing artifacts for the container...")
    artifacts = client.artifacts.list(_filter_container_id=container_id)
    print(f"Total artifacts in container: {artifacts.get('count', 'unknown')}")
    
    # Optional: Run a playbook (uncomment if you have playbooks configured)
    # print("\n6. Running a playbook...")
    # playbook_run = client.playbooks.run(
    #     container_id=container_id,
    #     playbook_name='your_playbook_name'
    # )
    # print(f"Playbook run ID: {playbook_run['playbook_run_id']}")
    
    # Clean up: Delete the test container
    print("\n7. Cleaning up - deleting the test container...")
    delete_response = client.containers.delete(container_id)
    print(f"Container deleted: {delete_response.get('success', False)}")
    
    print("\nExample completed successfully!")

if __name__ == '__main__':
    main()

import os
from dotenv import load_dotenv
from splunk_soar import SoarClient

load_dotenv()

client = SoarClient(
    url=os.getenv('SOAR_URL'),
    token=os.getenv('SOAR_TOKEN'),
    verify=False
)

print("Querying valid container labels...")
try:
    # Query the label endpoint
    labels = client.get('/rest/container_label')
    print(f"\nFound {labels.get('count', 0)} labels:")
    for label in labels.get('data', []):
        print(f"  - {label.get('name')} (ID: {label.get('id')})")
except Exception as e:
    print(f"Error: {e}")

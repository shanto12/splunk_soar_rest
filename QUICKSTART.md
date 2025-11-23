# Quick Start Guide

This guide will help you get started with the Splunk SOAR REST API Client in 5 minutes.

## Prerequisites

- Python 3.8 or higher
- Access to a Splunk SOAR instance
- SOAR automation token or username/password

## Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd splunk_soar_rest

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install the package
pip install -e .
```

## Configuration

1. **Copy the example environment file:**
   ```bash
   cp .env.example .env
   ```

2. **Edit `.env` with your credentials:**
   ```bash
   SOAR_URL=https://your-soar-instance.com
   SOAR_TOKEN=your-automation-token-here
   SOAR_VERIFY_SSL=false  # Set to true for production
   ```

## Basic Usage

### Example 1: List Containers

```python
from src.splunk_soar.client import SoarClient
import os
from dotenv import load_dotenv

load_dotenv()

# Initialize client in read-only mode (safe for exploration)
client = SoarClient(
    url=os.getenv('SOAR_URL'),
    token=os.getenv('SOAR_TOKEN'),
    verify=os.getenv('SOAR_VERIFY_SSL', 'false').lower() == 'true',
    read_only=True
)

# List containers
response = client.containers.list(page_size=10)
print(f"Total containers: {response['count']}")

for container in response['data']:
    print(f"ID: {container['id']}, Name: {container['name']}")
```

### Example 2: Get Container Details

```python
# Get specific container
container_id = 123
container = client.containers.get(container_id)

print(f"Container: {container['name']}")
print(f"Status: {container['status']}")
print(f"Severity: {container['severity']}")
```

### Example 3: Analyze Playbook Runs

```python
# Get playbook runs for a container
runs = client.playbooks.list(_filter_container=container_id)

for run in runs['data']:
    print(f"Playbook: {run['playbook']}")
    print(f"Status: {run['status']}")
    print(f"Start: {run['start_time']}")
```

## Using Analysis Scripts

Pre-built analysis scripts are available in `examples/analysis/`:

```bash
# Count all containers
python examples/analysis/count_containers.py

# Analyze container statistics
python examples/analysis/analyze_container_statistics.py

# Analyze playbook runs
python examples/analysis/analyze_playbook_runs.py
```

## Web GUI (AI Diagnostics)

Start the web-based AI diagnostics interface:

```bash
# On Windows
start_web_gui.bat

# On Linux/Mac
python web_server.py
```

Then open http://localhost:5000 in your browser.

## Read-Only vs Write Mode

**Read-Only Mode (Recommended for diagnostics):**
```python
client = SoarClient(url=url, token=token, read_only=True)
# All write operations will be blocked
```

**Write Mode (For automation):**
```python
client = SoarClient(url=url, token=token, read_only=False)
# Can create/update/delete resources
```

## Next Steps

- Explore more examples in `examples/` directory
- Read the full [README.md](README.md) for comprehensive documentation
- Check [CONTRIBUTING.md](CONTRIBUTING.md) if you want to contribute
- Review [SECURITY.md](SECURITY.md) for security best practices

## Getting Help

- Check the [README](README.md) for detailed documentation
- Look at example scripts in `examples/`
- Open an issue on GitHub for bugs or questions

## Common Issues

**SSL Certificate Errors:**
```bash
# For development/testing only
SOAR_VERIFY_SSL=false
```

**Authentication Errors:**
- Verify your token is correct
- Check token hasn't expired
- Ensure token has appropriate permissions

**Rate Limiting:**
```python
# Configure rate limiting
client = SoarClient(
    url=url,
    token=token,
    rate_limit=10  # Max 10 requests per second
)
```

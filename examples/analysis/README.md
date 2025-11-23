# Analysis Scripts

This directory contains example scripts for analyzing SOAR data.

## Container Analysis
- `count_containers.py` - Count total containers
- `find_latest_container.py` - Find the most recent container
- `count_by_label.py` - Group containers by label
- `get_containers_by_labels.py` - Retrieve containers for specific labels
- `analyze_container_statistics.py` - Comprehensive container statistics

## Artifact Analysis
- `analyze_artifact_fields.py` - Analyze artifact field population
- `explore_detection_type.py` - Explore detection_type field variations
- `find_containers_by_detection_type.py` - Find containers by detection type
- `find_different_detection_types.py` - Search for varied detection types

## Playbook Analysis
- `analyze_playbook_runs.py` - Analyze playbook execution statistics

## Utilities
- `check_total_count.py` - Quick container count check
- `query_labels.py` - Query available labels

## Usage

All scripts use environment variables from `.env` file in the root directory:
```bash
python analyze_container_statistics.py
```

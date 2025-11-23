"""
Tool registry for SOAR API methods that can be called by agentic AI.

This module defines all available SOAR API methods as tools that the AI can use
to iteratively investigate container issues.
"""

from typing import List, Dict, Any


# Tool definitions for OpenAI/Grok function calling format
SOAR_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_container_details",
            "description": "Get detailed information about a specific SOAR container including its status, severity, labels, and metadata",
            "parameters": {
                "type": "object",
                "properties": {
                    "container_id": {
                        "type": "integer",
                        "description": "The ID of the container to retrieve"
                    }
                },
                "required": ["container_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_playbook_run_details",
            "description": "Get detailed information about a specific playbook run including status, start/end times, and messages",
            "parameters": {
                "type": "object",
                "properties": {
                    "container_id": {
                        "type": "integer",
                        "description": "The container ID that the playbook ran on"
                    },
                    "playbook_run_id": {
                        "type": "integer",
                        "description": "The ID of the specific playbook run (optional - if not provided, returns all runs for the container)"
                    }
                },
                "required": ["container_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_action_results",
            "description": "Get results from a specific action run including success/failure status and result data",
            "parameters": {
                "type": "object",
                "properties": {
                    "action_run_id": {
                        "type": "integer",
                        "description": "The ID of the action run"
                    }
                },
                "required": ["action_run_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_artifact_details",
            "description": "Get details of a specific artifact including its CEF data and metadata",
            "parameters": {
                "type": "object",
                "properties": {
                    "artifact_id": {
                        "type": "integer",
                        "description": "The ID of the artifact"
                    }
                },
                "required": ["artifact_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_container_artifacts",
            "description": "List all artifacts in a container",
            "parameters": {
                "type": "object",
                "properties": {
                    "container_id": {
                        "type": "integer",
                        "description": "The ID of the container"
                    }
                },
                "required": ["container_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_playbook_source",
            "description": "Get the Python source code of a playbook to analyze its logic",
            "parameters": {
                "type": "object",
                "properties": {
                    "playbook_id": {
                        "type": "integer",
                        "description": "The ID of the playbook"
                    }
                },
                "required": ["playbook_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_custom_function_source",
            "description": "Get the source code of a custom function to analyze its implementation",
            "parameters": {
                "type": "object",
                "properties": {
                    "function_id": {
                        "type": "integer",
                        "description": "The ID of the custom function"
                    }
                },
                "required": ["function_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_app_details",
            "description": "Get details about a SOAR app including its configuration and capabilities",
            "parameters": {
                "type": "object",
                "properties": {
                    "app_id": {
                        "type": "integer",
                        "description": "The ID of the app"
                    }
                },
                "required": ["app_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_container_notes",
            "description": "List all notes attached to a container",
            "parameters": {
                "type": "object",
                "properties": {
                    "container_id": {
                        "type": "integer",
                        "description": "The ID of the container"
                    }
                },
                "required": ["container_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_app_run_details",
            "description": "Get detailed information about an app run including logs and output",
            "parameters": {
                "type": "object",
                "properties": {
                    "app_run_id": {
                        "type": "integer",
                        "description": "The ID of the app run"
                    }
                },
                "required": ["app_run_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_playbook_runs_history",
            "description": "Get all runs of a specific playbook across multiple containers to analyze patterns",
            "parameters": {
                "type": "object",
                "properties": {
                    "playbook_id": {
                        "type": "integer",
                        "description": "The ID of the playbook"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of runs to retrieve (default: 10)",
                        "default": 10
                    }
                },
                "required": ["playbook_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_playbook_statistics",
            "description": "Get success/failure statistics and performance metrics for a playbook",
            "parameters": {
                "type": "object",
                "properties": {
                    "playbook_id": {
                        "type": "integer",
                        "description": "The ID of the playbook"
                    }
                },
                "required": ["playbook_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "compare_playbook_runs",
            "description": "Compare successful vs failed runs to identify patterns and differences",
            "parameters": {
                "type": "object",
                "properties": {
                    "playbook_id": {
                        "type": "integer",
                        "description": "The ID of the playbook"
                    },
                    "success_run_id": {
                        "type": "integer",
                        "description": "ID of a successful run to compare"
                    },
                    "failed_run_id": {
                        "type": "integer",
                        "description": "ID of a failed run to compare"
                    }
                },
                "required": ["playbook_id", "success_run_id", "failed_run_id"]
            }
        }
    }
]


def get_tool_names() -> List[str]:
    """Get list of all available tool names."""
    return [tool["function"]["name"] for tool in SOAR_TOOLS]


def get_tool_by_name(name: str) -> Dict[str, Any]:
    """Get tool definition by name."""
    for tool in SOAR_TOOLS:
        if tool["function"]["name"] == name:
            return tool
    return None

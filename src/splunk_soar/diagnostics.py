"""
Diagnostic helper module for AI-assisted debugging.
Gathers complete container history for troubleshooting.
"""

from typing import Dict, Any, List
import json


class ContainerDiagnostics:
    """
    Helper class to gather complete diagnostic information about a container
    for AI-assisted debugging and troubleshooting.
    """

    def __init__(self, client):
        """
        Initialize diagnostics helper.

        Args:
            client: SoarClient instance (should be in read-only mode for safety)
        """
        self.client = client

    def get_complete_container_diagnostics(
        self, container_id: int, last_batch_only: bool = False
    ) -> Dict[str, Any]:
        """
        Gather ALL diagnostic information about a container for AI analysis.

        This method collects:
        - Container details
        - All playbook runs and their details (or just last batch)
        - All action runs and their results (or just last batch)
        - Playbook source code
        - Artifacts
        - Notes
        - Timeline of events

        Args:
            container_id (int): The ID of the container to diagnose.
            last_batch_only (bool): If True, only get the most recent batch of runs.
                                   Useful when testing playbooks multiple times on same container.

        Returns:
            Dict[str, Any]: Complete diagnostic data ready for AI analysis.
        """
        diagnostics = {
            "container_id": container_id,
            "container": None,
            "playbook_runs": [],
            "action_runs": [],
            "artifacts": [],
            "notes": [],
            "timeline": [],
            "errors": [],
            "last_batch_only": last_batch_only,
        }

        # 1. Get container details
        try:
            container = self.client.containers.get(container_id)
            diagnostics["container"] = container
            diagnostics["timeline"].append(
                {
                    "event": "container_created",
                    "time": container.get("create_time"),
                    "details": f"Container '{container.get('name')}' created with severity {container.get('severity')}",
                }
            )
        except Exception as e:
            diagnostics["errors"].append(f"Failed to get container: {e}")

        # 2. Get all playbook runs
        try:
            playbook_runs = self.client.containers.get_playbook_runs(container_id)
            all_runs = playbook_runs.get("data", [])

            # If last_batch_only, filter to most recent batch
            if last_batch_only and all_runs:
                # Sort by start time (most recent first)
                all_runs.sort(key=lambda x: x.get("start_time", ""), reverse=True)

                # Get the most recent start time
                latest_time = all_runs[0].get("start_time", "")

                # Find all runs that started within 5 minutes of the latest
                # This captures a "batch" of runs that were triggered together
                from datetime import datetime, timedelta

                try:
                    latest_dt = datetime.fromisoformat(
                        latest_time.replace("Z", "+00:00")
                    )
                    batch_cutoff = latest_dt - timedelta(minutes=5)

                    filtered_runs = []
                    for run in all_runs:
                        run_time = run.get("start_time", "")
                        if run_time:
                            run_dt = datetime.fromisoformat(
                                run_time.replace("Z", "+00:00")
                            )
                            if run_dt >= batch_cutoff:
                                filtered_runs.append(run)

                    all_runs = filtered_runs
                except Exception as e:
                    # If time parsing fails, just take the first 5 runs
                    all_runs = all_runs[:5]

            for run in all_runs:
                run_data = {
                    "run_id": run.get("id"),
                    "playbook_id": run.get("playbook"),
                    "status": run.get("status"),
                    "start_time": run.get("start_time"),
                    "end_time": run.get("end_time"),
                    "message": run.get("message"),
                    "playbook_details": None,
                    "playbook_source": None,
                }

                # Get playbook details
                playbook_id = run.get("playbook")
                if playbook_id:
                    try:
                        playbook_details = self.client.playbooks.get_playbook_details(
                            playbook_id
                        )
                        run_data["playbook_details"] = playbook_details
                        run_data["playbook_name"] = playbook_details.get("name")

                        # Get playbook source
                        source = self.client.playbooks.get_playbook_python_source(
                            playbook_id
                        )
                        run_data["playbook_source"] = source

                        # Extract and get custom function source code
                        run_data["custom_functions"] = self._extract_custom_functions(
                            source
                        )
                    except Exception as e:
                        run_data["error"] = f"Failed to get playbook details: {e}"

                diagnostics["playbook_runs"].append(run_data)
                diagnostics["timeline"].append(
                    {
                        "event": "playbook_run",
                        "time": run.get("start_time"),
                        "details": f"Playbook {run_data.get('playbook_name', playbook_id)} - Status: {run.get('status')}",
                    }
                )
        except Exception as e:
            diagnostics["errors"].append(f"Failed to get playbook runs: {e}")

        # 3. Get all action runs
        try:
            action_runs = self.client.containers.get_action_runs(container_id)
            all_actions = action_runs.get("data", [])

            # If last_batch_only, filter to most recent batch
            if last_batch_only and all_actions:
                all_actions.sort(key=lambda x: x.get("start_time", ""), reverse=True)

                latest_time = all_actions[0].get("start_time", "")

                from datetime import datetime, timedelta

                try:
                    latest_dt = datetime.fromisoformat(
                        latest_time.replace("Z", "+00:00")
                    )
                    batch_cutoff = latest_dt - timedelta(minutes=5)

                    filtered_actions = []
                    for action in all_actions:
                        action_time = action.get("start_time", "")
                        if action_time:
                            action_dt = datetime.fromisoformat(
                                action_time.replace("Z", "+00:00")
                            )
                            if action_dt >= batch_cutoff:
                                filtered_actions.append(action)

                    all_actions = filtered_actions
                except Exception as e:
                    all_actions = all_actions[:10]

            for action in all_actions:
                action_id = action.get("id")
                action_data = {
                    "action_run_id": action_id,
                    "action": action.get("action"),
                    "app": action.get("app"),
                    "status": action.get("status"),
                    "start_time": action.get("start_time"),
                    "end_time": action.get("end_time"),
                    "results": None,
                    "app_runs": [],
                }

                # Get action results
                if action_id:
                    try:
                        results = self.client.actions.get_action_results(action_id)
                        action_data["results"] = results

                        # Get app runs
                        app_runs = self.client.actions.get_app_runs(action_id)
                        action_data["app_runs"] = (
                            app_runs.get("data", [])
                            if isinstance(app_runs, dict)
                            else []
                        )
                    except Exception as e:
                        action_data["error"] = f"Failed to get action results: {e}"

                diagnostics["action_runs"].append(action_data)
                diagnostics["timeline"].append(
                    {
                        "event": "action_run",
                        "time": action.get("start_time"),
                        "details": f"Action {action.get('action')} on app {action.get('app')} - Status: {action.get('status')}",
                    }
                )
        except Exception as e:
            diagnostics["errors"].append(f"Failed to get action runs: {e}")

        # 4. Get artifacts
        try:
            artifacts = self.client.artifacts.list(_filter_container=container_id)
            diagnostics["artifacts"] = artifacts.get("data", [])
        except Exception as e:
            diagnostics["errors"].append(f"Failed to get artifacts: {e}")

        # 5. Get notes
        try:
            notes = self.client.notes.list_by_container(container_id)
            diagnostics["notes"] = notes.get("data", [])
        except Exception as e:
            diagnostics["errors"].append(f"Failed to get notes: {e}")

        # Sort timeline by time
        diagnostics["timeline"].sort(key=lambda x: x.get("time") or "")

        return diagnostics

    def _extract_custom_functions(
        self, playbook_source: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Extract custom function IDs from playbook source code and retrieve their source.

        Args:
            playbook_source: Playbook source dictionary containing Python code

        Returns:
            List of custom function details with source code
        """
        import re

        custom_functions = []

        try:
            # Get the Python code from the source
            python_code = (
                playbook_source.get("python", "")
                if isinstance(playbook_source, dict)
                else str(playbook_source)
            )

            if not python_code:
                return custom_functions

            # Pattern to match custom function calls like: custom_function("local/function_name", ...)
            # or phantom.custom_function(...)
            pattern = r'custom_function\s*\(\s*["\']([^"\']+)["\']'
            matches = re.findall(pattern, python_code)

            # Extract unique custom function names
            unique_functions = set(matches)

            for func_name in unique_functions:
                try:
                    # Try to get custom function details by name
                    # The API might use name or ID, so we'll try to list and find by name
                    all_funcs = self.client.custom_functions.list()

                    if isinstance(all_funcs, dict) and "data" in all_funcs:
                        for func in all_funcs["data"]:
                            # Match by name (handle local/repo prefix)
                            func_full_name = func.get("name", "")
                            if (
                                func_name in func_full_name
                                or func_full_name in func_name
                            ):
                                func_id = func.get("id")
                                if func_id:
                                    # Get full details including source code
                                    func_details = self.client.custom_functions.get(
                                        func_id
                                    )
                                    custom_functions.append(
                                        {
                                            "name": func_name,
                                            "id": func_id,
                                            "details": func_details,
                                            "code": func_details.get(
                                                "code", func_details.get("python", "")
                                            ),
                                        }
                                    )
                                    break
                except Exception as e:
                    custom_functions.append(
                        {
                            "name": func_name,
                            "error": f"Failed to retrieve custom function: {e}",
                        }
                    )
        except Exception as e:
            # If extraction fails, just return empty list
            pass

        return custom_functions

    def analyze_with_ai(
        self,
        diagnostics: Dict[str, Any],
        ai_provider: str = "gemini",
        api_key: str = None,
        model: str = None,
        custom_prompt: str = None,
    ) -> Dict[str, Any]:
        """
        Analyze diagnostic data using AI to identify issues and suggest fixes.

        Args:
            diagnostics (Dict[str, Any]): Diagnostic data from get_complete_container_diagnostics.
            ai_provider (str): AI provider to use ('gemini', 'openai', 'anthropic', 'grok').
            api_key (str): API key for the AI provider.
            model (str, optional): Specific model to use. Defaults to provider's best model.
            custom_prompt (str, optional): Custom prompt to prepend to the diagnostic report.

        Returns:
            Dict[str, Any]: AI analysis results including diagnosis, root cause, and recommendations.
        """
        # Format diagnostics for AI
        report = self.format_for_ai_analysis(diagnostics)

        # Build prompt
        if custom_prompt:
            prompt = custom_prompt + "\n\n" + report
        else:
            prompt = f"""You are an expert Splunk SOAR analyst. Analyze the following container diagnostic report and provide:

1. **Summary**: Brief overview of what happened
2. **Status**: Overall success/failure status
3. **Issues Found**: List any errors, failures, or problems
4. **Root Cause**: Identify the root cause of any failures
5. **Recommendations**: Specific steps to fix the issues
6. **Best Practices**: Suggestions to prevent future issues

DIAGNOSTIC REPORT:
{report}

Provide your analysis in a structured format."""

        # Call appropriate AI provider
        if ai_provider.lower() == "gemini":
            return self._analyze_with_gemini(prompt, api_key, model)
        elif ai_provider.lower() == "openai":
            return self._analyze_with_openai(prompt, api_key, model)
        elif ai_provider.lower() == "anthropic":
            return self._analyze_with_anthropic(prompt, api_key, model)
        elif ai_provider.lower() == "grok":
            return self._analyze_with_grok(prompt, api_key, model)
        else:
            raise ValueError(
                f"Unsupported AI provider: {ai_provider}. Use 'gemini', 'openai', 'anthropic', or 'grok'."
            )

    def _analyze_with_gemini(
        self, prompt: str, api_key: str, model: str = None
    ) -> Dict[str, Any]:
        """Analyze with Google Gemini."""
        try:
            import google.generativeai as genai

            genai.configure(api_key=api_key)
            model_name = model or "gemini-pro"
            model_instance = genai.GenerativeModel(model_name)

            response = model_instance.generate_content(prompt)

            return {
                "provider": "gemini",
                "model": model_name,
                "analysis": response.text,
                "success": True,
            }
        except ImportError:
            return {
                "provider": "gemini",
                "success": False,
                "error": "google-generativeai package not installed. Install with: pip install google-generativeai",
            }
        except Exception as e:
            return {"provider": "gemini", "success": False, "error": str(e)}

    def _analyze_with_openai(
        self, prompt: str, api_key: str, model: str = None
    ) -> Dict[str, Any]:
        """Analyze with OpenAI."""
        try:
            import openai

            client = openai.OpenAI(api_key=api_key)
            model_name = model or "gpt-4"

            response = client.chat.completions.create(
                model=model_name,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert Splunk SOAR analyst.",
                    },
                    {"role": "user", "content": prompt},
                ],
            )

            return {
                "provider": "openai",
                "model": model_name,
                "analysis": response.choices[0].message.content,
                "success": True,
            }
        except ImportError:
            return {
                "provider": "openai",
                "success": False,
                "error": "openai package not installed. Install with: pip install openai",
            }
        except Exception as e:
            return {"provider": "openai", "success": False, "error": str(e)}

    def _analyze_with_anthropic(
        self, prompt: str, api_key: str, model: str = None
    ) -> Dict[str, Any]:
        """Analyze with Anthropic Claude."""
        try:
            import anthropic

            client = anthropic.Anthropic(api_key=api_key)
            model_name = model or "claude-3-opus-20240229"

            response = client.messages.create(
                model=model_name,
                max_tokens=4096,
                messages=[{"role": "user", "content": prompt}],
            )

            return {
                "provider": "anthropic",
                "model": model_name,
                "analysis": response.content[0].text,
                "success": True,
            }
        except ImportError:
            return {
                "provider": "anthropic",
                "success": False,
                "error": "anthropic package not installed. Install with: pip install anthropic",
            }
        except Exception as e:
            return {"provider": "anthropic", "success": False, "error": str(e)}

    def _analyze_with_grok(
        self, prompt: str, api_key: str, model: str = None
    ) -> Dict[str, Any]:
        """Analyze with xAI Grok."""
        try:
            import openai  # Grok uses OpenAI-compatible API

            client = openai.OpenAI(api_key=api_key, base_url="https://api.x.ai/v1")
            model_name = (
                model or "grok-2-1212"
            )  # Fast reasoning model with 2M token context

            response = client.chat.completions.create(
                model=model_name,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert Splunk SOAR analyst.",
                    },
                    {"role": "user", "content": prompt},
                ],
            )

            return {
                "provider": "grok",
                "model": model_name,
                "analysis": response.choices[0].message.content,
                "success": True,
            }
        except ImportError:
            return {
                "provider": "grok",
                "success": False,
                "error": "openai package not installed. Install with: pip install openai",
            }
        except Exception as e:
            return {"provider": "grok", "success": False, "error": str(e)}

    def analyze_with_agentic_ai(
        self,
        container_id: int,
        ai_provider: str = "grok",
        api_key: str = None,
        model: str = None,
        max_iterations: int = 5,
        custom_prompt: str = None,
    ) -> Dict[str, Any]:
        """
        Analyze container with agentic AI that can make iterative API calls.

        This method enables the AI to iteratively investigate issues by making
        additional SOAR API calls based on what it discovers in the analysis.

        Args:
            container_id: Container to analyze
            ai_provider: AI provider (must support function calling: grok, openai, gemini, anthropic)
            api_key: API key for the provider
            model: Model to use (optional, uses provider default)
            max_iterations: Maximum number of tool-calling iterations (default: 5)
            custom_prompt: Optional custom prompt to guide analysis

        Returns:
            Complete analysis with all tool calls and results
        """
        from .tool_registry import SOAR_TOOLS
        from .tool_executor import ToolExecutor

        # Get initial diagnostics
        initial_data = self.get_complete_container_diagnostics(
            container_id=container_id, last_batch_only=True
        )

        # Format initial diagnostic report
        initial_report = self.format_for_ai_analysis(initial_data)

        # Initialize tool executor
        tool_executor = ToolExecutor(self.client)

        # Conversation history
        messages = []
        tool_calls_made = []

        # System prompt
        system_prompt = """You are an expert Splunk SOAR analyst with the ability to investigate issues by making API calls to gather more information.

Analyze the provided diagnostic data and use the available tools to gather any additional information needed to identify the root cause of issues.

Be methodical and explain your reasoning for each tool call. When you have enough information to provide a complete root cause analysis, provide your final analysis without calling more tools.

Available tools allow you to:
- Get detailed container, playbook, action, and artifact information
- Retrieve playbook and custom function source code
- List artifacts and notes
- Get app details and app run information

Use tools strategically to investigate specific issues you identify."""

        # Initial user message
        user_message = (
            custom_prompt
            or f"Analyze container {container_id} for issues and suggest fixes."
        )
        user_message += f"\n\nInitial Diagnostic Report:\n{initial_report}"

        messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": user_message})

        # Iterative analysis loop
        final_analysis = None
        for iteration in range(max_iterations):
            # Call AI with function calling enabled
            if ai_provider.lower() in ["grok", "openai"]:
                response = self._call_openai_with_tools(
                    messages=messages,
                    tools=SOAR_TOOLS,
                    api_key=api_key,
                    model=model
                    or ("grok-2-1212" if ai_provider.lower() == "grok" else "gpt-4"),
                    base_url=(
                        "https://api.x.ai/v1" if ai_provider.lower() == "grok" else None
                    ),
                )
            else:
                return {
                    "success": False,
                    "error": f"Agentic AI not yet implemented for provider: {ai_provider}. Currently supports: grok, openai",
                }

            # Get the assistant's message
            assistant_message = response.choices[0].message

            # Add assistant message to conversation
            messages.append(
                {
                    "role": "assistant",
                    "content": assistant_message.content,
                    "tool_calls": (
                        assistant_message.tool_calls
                        if hasattr(assistant_message, "tool_calls")
                        and assistant_message.tool_calls
                        else None
                    ),
                }
            )

            # Check if AI wants to call tools
            if (
                hasattr(assistant_message, "tool_calls")
                and assistant_message.tool_calls
            ):
                # Execute each tool call
                for tool_call in assistant_message.tool_calls:
                    tool_name = tool_call.function.name
                    tool_args = json.loads(tool_call.function.arguments)

                    # Execute the tool
                    tool_result = tool_executor.execute_tool(
                        tool_name=tool_name, parameters=tool_args
                    )

                    # Track tool calls
                    tool_calls_made.append(
                        {
                            "iteration": iteration + 1,
                            "tool": tool_name,
                            "parameters": tool_args,
                            "result": tool_result,
                        }
                    )

                    # Add tool result to conversation
                    messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": json.dumps(tool_result, indent=2),
                        }
                    )
            else:
                # AI has finished analysis (no more tool calls)
                final_analysis = assistant_message.content
                break

        # If we hit max iterations, use the last response
        if final_analysis is None:
            final_analysis = messages[-1].get(
                "content", "Analysis incomplete - reached maximum iterations"
            )

        return {
            "success": True,
            "analysis": final_analysis,
            "tool_calls_made": tool_calls_made,
            "iterations": iteration + 1,
            "provider": ai_provider,
            "model": model
            or ("grok-2-1212" if ai_provider.lower() == "grok" else "gpt-4"),
            "agentic_mode": True,
        }

    def _call_openai_with_tools(
        self,
        messages: List[Dict[str, Any]],
        tools: List[Dict[str, Any]],
        api_key: str,
        model: str,
        base_url: str = None,
    ) -> Any:
        """Call OpenAI-compatible API with function calling support."""
        import openai

        client_args = {"api_key": api_key}
        if base_url:
            client_args["base_url"] = base_url

        client = openai.OpenAI(**client_args)

        response = client.chat.completions.create(
            model=model, messages=messages, tools=tools, tool_choice="auto"
        )

        return response

    def format_for_ai_analysis(self, diagnostics: Dict[str, Any]) -> str:
        """
        Format diagnostic data into a readable text format for AI analysis.

        Args:
            diagnostics (Dict[str, Any]): Diagnostic data from get_complete_container_diagnostics.

        Returns:
            str: Formatted text ready for AI analysis.
        """
        output = []
        output.append("=" * 80)
        output.append("SPLUNK SOAR CONTAINER DIAGNOSTIC REPORT")
        output.append("=" * 80)
        output.append("")

        # Container info
        container = diagnostics.get("container", {})
        output.append(f"Container ID: {diagnostics['container_id']}")
        output.append(f"Name: {container.get('name', 'N/A')}")
        output.append(f"Label: {container.get('label', 'N/A')}")
        output.append(f"Status: {container.get('status', 'N/A')}")
        output.append(f"Severity: {container.get('severity', 'N/A')}")
        output.append(f"Created: {container.get('create_time', 'N/A')}")
        output.append("")

        # Timeline
        output.append("=" * 80)
        output.append("TIMELINE OF EVENTS")
        output.append("=" * 80)
        for event in diagnostics.get("timeline", []):
            output.append(f"[{event.get('time', 'N/A')}] {event.get('event').upper()}")
            output.append(f"  {event.get('details')}")
        output.append("")

        # Playbook runs
        output.append("=" * 80)
        output.append(
            f"PLAYBOOK RUNS ({len(diagnostics.get('playbook_runs', []))} total)"
        )
        output.append("=" * 80)
        for i, run in enumerate(diagnostics.get("playbook_runs", []), 1):
            output.append(f"\n--- Playbook Run #{i} ---")
            output.append(f"Run ID: {run.get('run_id')}")
            output.append(
                f"Playbook: {run.get('playbook_name', run.get('playbook_id'))}"
            )
            output.append(f"Playbook ID: {run.get('playbook_id')}")
            output.append(f"Status: {run.get('status')}")
            output.append(f"Start: {run.get('start_time')}")
            output.append(f"End: {run.get('end_time')}")
            if run.get("message"):
                output.append(f"Message: {run.get('message')[:200]}...")
            if run.get("error"):
                output.append(f"ERROR: {run.get('error')}")

            # Include playbook Python source code for AI analysis
            if run.get("playbook_source"):
                output.append(f"\n📝 PLAYBOOK PYTHON SOURCE CODE:")
                output.append(
                    f"Playbook: {run.get('playbook_name', run.get('playbook_id'))}"
                )
                output.append("-" * 80)

                source = run["playbook_source"]
                # The source is a dict with 'python' key containing the code
                if isinstance(source, dict):
                    python_code = source.get("python", "")
                    if python_code:
                        output.append(python_code)
                    else:
                        # Try other possible keys
                        output.append(json.dumps(source, indent=2))
                else:
                    output.append(str(source))

                output.append("-" * 80)

            # Include custom function source code
            if run.get("custom_functions"):
                output.append(f"\n🔧 CUSTOM FUNCTIONS USED:")
                for cf in run["custom_functions"]:
                    output.append(f"\nCustom Function: {cf.get('name')}")
                    if cf.get("error"):
                        output.append(f"  ERROR: {cf.get('error')}")
                    elif cf.get("code"):
                        output.append("-" * 80)
                        output.append(cf["code"])
                        output.append("-" * 80)
        output.append("")

        # Action runs
        output.append("=" * 80)
        output.append(f"ACTION RUNS ({len(diagnostics.get('action_runs', []))} total)")
        output.append("=" * 80)
        for i, action in enumerate(diagnostics.get("action_runs", []), 1):
            output.append(f"\n--- Action Run #{i} ---")
            output.append(f"Action Run ID: {action.get('action_run_id')}")
            output.append(f"Action: {action.get('action')}")
            output.append(f"App: {action.get('app')}")
            output.append(f"Status: {action.get('status')}")
            output.append(f"Start: {action.get('start_time')}")
            output.append(f"End: {action.get('end_time')}")
            if action.get("results"):
                output.append(
                    f"Results: {json.dumps(action['results'], indent=2)[:500]}..."
                )
            if action.get("error"):
                output.append(f"ERROR: {action.get('error')}")
        output.append("")

        # Artifacts
        output.append("=" * 80)
        output.append(f"ARTIFACTS ({len(diagnostics.get('artifacts', []))} total)")
        output.append("=" * 80)
        for artifact in diagnostics.get("artifacts", []):
            output.append(
                f"- {artifact.get('name', 'Unnamed')}: {artifact.get('cef', {})}"
            )
        output.append("")

        # Errors
        if diagnostics.get("errors"):
            output.append("=" * 80)
            output.append("ERRORS ENCOUNTERED")
            output.append("=" * 80)
            for error in diagnostics["errors"]:
                output.append(f"❌ {error}")
            output.append("")

        output.append("=" * 80)
        output.append("END OF DIAGNOSTIC REPORT")
        output.append("=" * 80)

        return "\n".join(output)

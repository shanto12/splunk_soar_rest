"""
Flask web server for SOAR AI Diagnostics GUI.
Enhanced with conversation management and cost tracking.
"""

from flask import Flask, render_template, request, jsonify, send_from_directory
from splunk_soar import SoarClient, ContainerDiagnostics
from splunk_soar.playbook_analyzer import PlaybookAnalyzer
from splunk_soar.cost_tracker import CostTracker
from splunk_soar.conversation_manager import ConversationManager
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

app = Flask(__name__, static_folder='web_gui', template_folder='web_gui')

# Initialize managers
cost_tracker = CostTracker()
conversation_manager = ConversationManager()

@app.route('/')
def index():
    """Serve the main GUI page."""
    return send_from_directory('web_gui', 'index.html')

@app.route('/styles.css')
def serve_css():
    """Serve the CSS file."""
    return send_from_directory('web_gui', 'styles.css')

@app.route('/app.js')
def serve_js():
    """Serve the JavaScript file."""
    return send_from_directory('web_gui', 'app.js')

@app.route('/analyze', methods=['POST'])
def analyze():
    """
    Analyze a container with AI.
    Enhanced with conversation support and cost tracking.
    
    Request JSON:
    {
        "container_id": 123,
        "ai_provider": "grok",
        "last_batch_only": true,
        "custom_prompt": "optional custom prompt",
        "conversation_id": "conv_123" (optional),
        "continue_conversation": true (optional),
        "agentic_mode": false (optional)
    }
    """
    try:
        data = request.json
        container_id = data.get('container_id')
        ai_provider = data.get('ai_provider', os.getenv('AI_PROVIDER', 'grok'))
        last_batch_only = data.get('last_batch_only', True)
        custom_prompt = data.get('custom_prompt')
        conversation_id = data.get('conversation_id')
        continue_conversation = data.get('continue_conversation', False)
        
        # Validate inputs
        if not container_id:
            return jsonify({
                'success': False,
                'error': 'Container ID is required'
            }), 400
        
        # Validate container_id is a positive integer
        try:
            container_id = int(container_id)
            if container_id <= 0:
                return jsonify({
                    'success': False,
                    'error': 'Container ID must be a positive integer'
                }), 400
        except (ValueError, TypeError):
            return jsonify({
                'success': False,
                'error': 'Container ID must be a valid integer'
            }), 400
        
        # Create or get conversation
        if continue_conversation and conversation_id:
            # Continue existing conversation
            conv = conversation_manager.get_conversation(conversation_id)
            if not conv:
                return jsonify({
                    'success': False,
                    'error': f'Conversation {conversation_id} not found'
                }), 404
        else:
            # Create new conversation
            conversation_id = conversation_manager.create_conversation()
        
        # Create SOAR client (read-only mode)
        soar_url = os.getenv('SOAR_URL')
        soar_token = os.getenv('SOAR_TOKEN')
        soar_verify = os.getenv('SOAR_VERIFY_SSL', 'false').lower() == 'true'
        
        if not soar_url or not soar_token:
            return jsonify({
                'success': False,
                'error': 'SOAR_URL and SOAR_TOKEN must be set in .env file'
            }), 500
        
        client = SoarClient(
            url=soar_url,
            token=soar_token,
            verify=soar_verify,
            read_only=True
        )
        
        # Get agentic mode flag
        agentic_mode = data.get('agentic_mode', False)
        
        # Get API key and model (needed for both agentic and standard analysis)
        api_key_map = {
            'gemini': os.getenv('GEMINI_API_KEY'),
            'openai': os.getenv('OPENAI_API_KEY'),
            'anthropic': os.getenv('ANTHROPIC_API_KEY'),
            'grok': os.getenv('GROK_API_KEY')
        }
        
        api_key = api_key_map.get(ai_provider)
        if not api_key or api_key == f'your-{ai_provider}-api-key-here':
            return jsonify({
                'success': False,
                'error': f'{ai_provider.upper()}_API_KEY not set in .env file'
            }), 500
        
        # Get model
        model_map = {
            'gemini': os.getenv('GEMINI_MODEL', 'gemini-pro'),
            'openai': os.getenv('OPENAI_MODEL', 'gpt-4'),
            'anthropic': os.getenv('ANTHROPIC_MODEL', 'claude-3-opus-20240229'),
            'grok': os.getenv('GROK_MODEL', 'grok-2-1212')
        }
        model = model_map.get(ai_provider)
        
        # Get diagnostics
        diag = ContainerDiagnostics(client)
        
        # Check if using agentic mode
        if agentic_mode:
            # Use agentic AI analysis
            result = diag.analyze_with_agentic_ai(
                container_id=container_id,
                ai_provider=ai_provider,
                api_key=api_key,
                model=model,
                max_iterations=5,
                custom_prompt=custom_prompt
            )
            
            if result['success']:
                analysis = result['analysis']
                tool_calls_made = result.get('tool_calls_made', [])
                
                # Count tokens (approximate for agentic mode)
                input_tokens = cost_tracker.count_tokens(custom_prompt or f"Analyze container {container_id}")
                output_tokens = cost_tracker.count_tokens(analysis)
                
                # Calculate cost
                cost_data = cost_tracker.calculate_cost(
                    ai_provider,
                    model,
                    input_tokens,
                    output_tokens
                )
                
                # Get context window
                context_window = cost_tracker.get_context_window(ai_provider, model)
                
                # Add user message to conversation
                user_message = custom_prompt or f"Analyze container {container_id} for issues and suggest fixes."
                conversation_manager.add_message(
                    conversation_id,
                    'user',
                    user_message,
                    {'container_id': container_id, 'agentic_mode': True}
                )
                
                # Add assistant message to conversation
                conversation_manager.add_message(
                    conversation_id,
                    'assistant',
                    analysis,
                    {
                        'tokens': {
                            'input': input_tokens,
                            'output': output_tokens
                        },
                        'cost': cost_data['total_cost'],
                        'model': model,
                        'container_id': container_id,
                        'agentic_mode': True,
                        'tool_calls_made': tool_calls_made,
                        'iterations': result.get('iterations', 0)
                    }
                )
                
                # Get updated conversation for totals
                conv = conversation_manager.get_conversation(conversation_id)
                
                return jsonify({
                    'success': True,
                    'analysis': analysis,
                    'provider': result['provider'],
                    'model': result['model'],
                    'conversation_id': conversation_id,
                    'agentic_mode': True,
                    'tool_calls_made': tool_calls_made,
                    'iterations': result.get('iterations', 0),
                    'cost': {
                        'input_tokens': input_tokens,
                        'output_tokens': output_tokens,
                        'total_tokens': input_tokens + output_tokens,
                        'input_cost': cost_data['input_cost'],
                        'output_cost': cost_data['output_cost'],
                        'total_cost': cost_data['total_cost'],
                        'formatted_cost': cost_tracker.format_cost(cost_data['total_cost']),
                        'currency': 'USD',
                        'pricing_available': cost_data['pricing_available']
                    },
                    'conversation': {
                        'total_messages': len(conv['messages']),
                        'total_tokens': conv['total_tokens'],
                        'total_cost': conv['total_cost'],
                        'formatted_total_cost': cost_tracker.format_cost(conv['total_cost']),
                        'context_window': context_window,
                        'context_used_percent': round((conv['total_tokens'] / context_window) * 100, 2)
                    }
                })
            else:
                return jsonify({
                    'success': False,
                    'error': result.get('error', 'Unknown error occurred')
                }), 500
        
        # Standard (non-agentic) analysis
        diagnostics = diag.get_complete_container_diagnostics(
            container_id=container_id,
            last_batch_only=last_batch_only
        )
        
        # Format diagnostic report
        diagnostic_report = diag.format_for_ai_analysis(diagnostics)
        
        # Build user message
        user_message = custom_prompt or f"Analyze container {container_id} for issues and suggest fixes."
        
        # Add user message to conversation
        conversation_manager.add_message(
            conversation_id,
            'user',
            user_message,
            {'container_id': container_id}
        )
        
        # Get conversation context if continuing
        context = []
        if continue_conversation:
            context = conversation_manager.get_context(conversation_id, max_messages=6)
        
        # API key and model already retrieved above
        
        # Build enhanced prompt with context
        if context and len(context) > 1:
            context_summary = f"\n\nPrevious conversation context:\n"
            for msg in context[:-1]:  # Exclude current message
                context_summary += f"{msg['role']}: {msg['content'][:100]}...\n"
            enhanced_prompt = context_summary + "\n" + user_message + "\n\n" + diagnostic_report
        else:
            enhanced_prompt = user_message + "\n\n" + diagnostic_report
        
        # Count input tokens
        input_tokens = cost_tracker.count_tokens(enhanced_prompt)
        
        # Analyze with AI
        result = diag.analyze_with_ai(
            diagnostics=diagnostics,
            ai_provider=ai_provider,
            api_key=api_key,
            model=model,
            custom_prompt=user_message
        )
        
        if result['success']:
            analysis = result['analysis']
            
            # Count output tokens
            output_tokens = cost_tracker.count_tokens(analysis)
            
            # Debug logging
            print(f"\n=== COST CALCULATION DEBUG ===")
            print(f"Provider: {ai_provider}")
            print(f"Model: {model}")
            print(f"Input tokens: {input_tokens}")
            print(f"Output tokens: {output_tokens}")
            
            # Calculate cost
            cost_data = cost_tracker.calculate_cost(
                ai_provider,
                model,
                input_tokens,
                output_tokens
            )
            
            print(f"Cost data: {cost_data}")
            print(f"===========================\n")
            
            # Get context window
            context_window = cost_tracker.get_context_window(ai_provider, model)
            
            # Add assistant message to conversation
            conversation_manager.add_message(
                conversation_id,
                'assistant',
                analysis,
                {
                    'tokens': {
                        'input': input_tokens,
                        'output': output_tokens
                    },
                    'cost': cost_data['total_cost'],
                    'model': model,
                    'container_id': container_id
                }
            )
            
            # Get updated conversation for totals
            conv = conversation_manager.get_conversation(conversation_id)
            
            return jsonify({
                'success': True,
                'analysis': analysis,
                'provider': result['provider'],
                'model': model,
                'conversation_id': conversation_id,
                'cost': {
                    'input_tokens': input_tokens,
                    'output_tokens': output_tokens,
                    'total_tokens': input_tokens + output_tokens,
                    'input_cost': cost_data['input_cost'],
                    'output_cost': cost_data['output_cost'],
                    'total_cost': cost_data['total_cost'],
                    'formatted_cost': cost_tracker.format_cost(cost_data['total_cost']),
                    'currency': 'USD',
                    'pricing_available': cost_data['pricing_available']
                },
                'conversation': {
                    'total_messages': len(conv['messages']),
                    'total_tokens': conv['total_tokens'],
                    'total_cost': conv['total_cost'],
                    'formatted_total_cost': cost_tracker.format_cost(conv['total_cost']),
                    'context_window': context_window,
                    'context_used_percent': round((conv['total_tokens'] / context_window) * 100, 2)
                }
            })
        else:
            return jsonify({
                'success': False,
                'error': result.get('error', 'Unknown error occurred')
            }), 500
            
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/conversations', methods=['GET'])
def list_conversations():
    """List all conversations."""
    try:
        conversations = conversation_manager.list_conversations(limit=50)
        return jsonify({
            'success': True,
            'conversations': conversations
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/conversation/<conv_id>', methods=['GET'])
def get_conversation(conv_id):
    """Get a specific conversation."""
    try:
        conversation = conversation_manager.get_conversation(conv_id)
        if not conversation:
            return jsonify({
                'success': False,
                'error': 'Conversation not found'
            }), 404
        
        return jsonify({
            'success': True,
            'conversation': conversation
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/conversation/new', methods=['POST'])
def create_conversation():
    """Create a new conversation."""
    try:
        data = request.json or {}
        title = data.get('title')
        
        conv_id = conversation_manager.create_conversation(title=title)
        conversation = conversation_manager.get_conversation(conv_id)
        
        return jsonify({
            'success': True,
            'conversation_id': conv_id,
            'conversation': conversation
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/analyze_playbook', methods=['POST'])
def analyze_playbook():
    """
    Analyze a playbook across multiple runs.
    
    Request JSON:
    {
        "playbook_identifier": "name or ID",
        "run_limit": 10,
        "ai_provider": "grok",
        "custom_prompt": "optional custom prompt",
        "conversation_id": "conv_123" (optional),
        "continue_conversation": true (optional),
        "agentic_mode": false (optional)
    }
    """
    try:
        data = request.json
        playbook_identifier = data.get('playbook_identifier')
        run_limit = data.get('run_limit', 10)
        ai_provider = data.get('ai_provider', os.getenv('AI_PROVIDER', 'grok'))
        custom_prompt = data.get('custom_prompt')
        conversation_id = data.get('conversation_id')
        continue_conversation = data.get('continue_conversation', False)
        agentic_mode = data.get('agentic_mode', True)  # Default to True for playbook analysis
        
        # Validate inputs
        if not playbook_identifier:
            return jsonify({
                'success': False,
                'error': 'Playbook name or ID is required'
            }), 400
        
        # Create or get conversation
        if continue_conversation and conversation_id:
            conv = conversation_manager.get_conversation(conversation_id)
            if not conv:
                return jsonify({
                    'success': False,
                    'error': f'Conversation {conversation_id} not found'
                }), 404
        else:
            conversation_id = conversation_manager.create_conversation()
        
        # Create SOAR client (read-only mode)
        soar_url = os.getenv('SOAR_URL')
        soar_token = os.getenv('SOAR_TOKEN')
        soar_verify = os.getenv('SOAR_VERIFY_SSL', 'false').lower() == 'true'
        
        if not soar_url or not soar_token:
            return jsonify({
                'success': False,
                'error': 'SOAR_URL and SOAR_TOKEN must be set in .env file'
            }), 500
        
        client = SoarClient(
            url=soar_url,
            token=soar_token,
            verify=soar_verify,
            read_only=True
        )
        
        # Get API key and model
        api_key_map = {
            'gemini': os.getenv('GEMINI_API_KEY'),
            'openai': os.getenv('OPENAI_API_KEY'),
            'anthropic': os.getenv('ANTHROPIC_API_KEY'),
            'grok': os.getenv('GROK_API_KEY')
        }
        
        api_key = api_key_map.get(ai_provider)
        if not api_key or api_key == f'your-{ai_provider}-api-key-here':
            return jsonify({
                'success': False,
                'error': f'{ai_provider.upper()}_API_KEY not set in .env file'
            }), 500
        
        model_map = {
            'gemini': os.getenv('GEMINI_MODEL', 'gemini-pro'),
            'openai': os.getenv('OPENAI_MODEL', 'gpt-4'),
            'anthropic': os.getenv('ANTHROPIC_MODEL', 'claude-3-opus-20240229'),
            'grok': os.getenv('GROK_MODEL', 'grok-2-1212')
        }
        model = model_map.get(ai_provider)
        
        # Create playbook analyzer
        analyzer = PlaybookAnalyzer(client)
        
        # Find playbook
        playbook = analyzer.find_playbook(playbook_identifier)
        if not playbook:
            return jsonify({
                'success': False,
                'error': f'Playbook "{playbook_identifier}" not found'
            }), 404
        
        playbook_id = playbook.get('id')
        
        # Analyze playbook
        result = analyzer.analyze_with_ai(
            playbook_id=playbook_id,
            ai_provider=ai_provider,
            api_key=api_key,
            model=model,
            run_limit=run_limit,
            custom_prompt=custom_prompt,
            agentic_mode=agentic_mode
        )
        
        if result.get('success'):
            analysis = result['analysis']
            
            # Count tokens
            user_message = custom_prompt or f"Analyze playbook {playbook.get('name')} for issues and patterns"
            input_tokens = cost_tracker.count_tokens(user_message)
            output_tokens = cost_tracker.count_tokens(analysis)
            
            # Calculate cost
            cost_data = cost_tracker.calculate_cost(
                ai_provider,
                model,
                input_tokens,
                output_tokens
            )
            
            # Get context window
            context_window = cost_tracker.get_context_window(ai_provider, model)
            
            # Add user message to conversation
            conversation_manager.add_message(
                conversation_id,
                'user',
                user_message,
                {
                    'playbook_id': playbook_id,
                    'playbook_name': playbook.get('name'),
                    'analysis_type': 'playbook'
                }
            )
            
            # Add assistant message to conversation
            conversation_manager.add_message(
                conversation_id,
                'assistant',
                analysis,
                {
                    'tokens': {
                        'input': input_tokens,
                        'output': output_tokens
                    },
                    'cost': cost_data['total_cost'],
                    'model': model,
                    'playbook_id': playbook_id,
                    'analysis_type': 'playbook',
                    'agentic_mode': agentic_mode
                }
            )
            
            # Get updated conversation
            conv = conversation_manager.get_conversation(conversation_id)
            
            return jsonify({
                'success': True,
                'analysis': analysis,
                'provider': result['provider'],
                'model': result['model'],
                'conversation_id': conversation_id,
                'playbook_info': result.get('playbook_info'),
                'statistics': result.get('statistics'),
                'common_failure_points': result.get('common_failure_points', []),
                'cost': {
                    'input_tokens': input_tokens,
                    'output_tokens': output_tokens,
                    'total_tokens': input_tokens + output_tokens,
                    'input_cost': cost_data['input_cost'],
                    'output_cost': cost_data['output_cost'],
                    'total_cost': cost_data['total_cost'],
                    'formatted_cost': cost_tracker.format_cost(cost_data['total_cost']),
                    'currency': 'USD',
                    'pricing_available': cost_data['pricing_available']
                },
                'conversation': {
                    'total_messages': len(conv['messages']),
                    'total_tokens': conv['total_tokens'],
                    'total_cost': conv['total_cost'],
                    'formatted_total_cost': cost_tracker.format_cost(conv['total_cost']),
                    'context_window': context_window,
                    'context_used_percent': round((conv['total_tokens'] / context_window) * 100, 2)
                }
            })
        else:
            return jsonify({
                'success': False,
                'error': result.get('error', 'Unknown error occurred')
            }), 500
            
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/health')
def health():
    """Health check endpoint."""
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    # Check if .env file exists
    if not os.path.exists('.env'):
        print("⚠️  WARNING: .env file not found!")
        print("Please copy .env.example to .env and configure your settings.")
        print("")
    
    print("="*70)
    print("🚀 SOAR AI Diagnostics Web Server")
    print("="*70)
    print("")
    print("Server starting on http://localhost:5000")
    print("")
    print("📋 Configuration:")
    print(f"  SOAR URL: {os.getenv('SOAR_URL', 'NOT SET')}")
    print(f"  AI Provider: {os.getenv('AI_PROVIDER', 'gemini')}")
    print("")
    print("🌐 Open your browser to: http://localhost:5000")
    print("")
    print("Press Ctrl+C to stop the server")
    print("="*70)
    print("")
    
    app.run(debug=True, host='0.0.0.0', port=5000)

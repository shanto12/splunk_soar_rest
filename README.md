# Splunk SOAR AI Diagnostics

A comprehensive Python library and web interface for interacting with Splunk SOAR via REST APIs, featuring AI-powered container diagnostics and playbook analysis.

## 🌟 Features

### Python REST Client
- **Authentication**: Token-based and Basic Auth support
- **Full CRUD Operations**: Containers, Artifacts, Playbooks, Actions
- **Comprehensive API Coverage**: 18+ endpoint categories
- **Read-Only Mode**: Safe diagnostics without modification risk

### AI-Powered Diagnostics Web GUI
- ✅ **Intelligent Analysis**: AI examines playbook runs, action results, and errors
- ✅ **Source Code Inspection**: Automatically retrieves and analyzes playbook and custom function source code
- ✅ **Multi-AI Support**: Choose from Grok, Gemini, OpenAI, or Claude
- ✅ **Cost Tracking**: Real-time token usage and cost monitoring
- ✅ **Conversation History**: Continue iterative debugging sessions
- ✅ **Modern UI**: Beautiful, responsive web interface

---

## 🚀 Quick Start

### 1. Installation

```bash
# Clone the repository
git clone <repository-url>
cd splunk_soar_rest

# Install dependencies
pip install -e .
```

### 2. Configuration

Copy the example configuration and add your credentials:

```bash
cp .env.example .env
```

Edit `.env`:

```bash
# SOAR Configuration
SOAR_URL=https://your-soar-instance.com
SOAR_TOKEN=your-automation-token
SOAR_VERIFY_SSL=false

# AI Provider (choose one: grok, gemini, openai, anthropic)
AI_PROVIDER=grok

# AI API Keys (set the one you're using)
GROK_API_KEY=your-grok-api-key-here
# GEMINI_API_KEY=your-gemini-api-key-here
# OPENAI_API_KEY=your-openai-api-key-here
# ANTHROPIC_API_KEY=your-anthropic-api-key-here
```

### 3. Start the Web Interface

```bash
python web_server.py
```

Then open your browser to: **http://localhost:5000**

---

## 💡 Using the Web Interface

1. **Enter Container ID**: The container you want to analyze
2. **Select AI Provider**: Grok (recommended - fast & cheap), Gemini, OpenAI, or Claude
3. **Optional: Custom Prompt**: Add specific analysis instructions (e.g., "Focus on timeout issues")
4. **Click "Analyze with AI"**: Get instant AI-powered diagnostics

### What Gets Analyzed

The AI receives comprehensive diagnostic data including:
- Container details and timeline
- All playbook runs with their status and messages
- **Playbook Python source code** for each run
- **Custom function source code** used in playbooks
- All action runs with results and app run details
- Artifacts and notes
- Error messages and failure details

The AI then provides:
- Summary of what happened
- Issues and errors found
- Root cause analysis
- **Specific code fixes and recommendations**
- Best practices to prevent future issues

---

## 📚 Python API Usage

### Basic Container Operations

```python
from splunk_soar import SoarClient

# Initialize client
client = SoarClient(
    url='https://your-soar-instance.com',
    token='your-automation-token',
    verify=False  # Set to True in production
)

# Create a container
container = client.containers.create(
    name='Security Incident',
    label='events',
    severity='medium'
)

# Get container details
container = client.containers.get(container_id=123)

# List containers
containers = client.containers.list()
```

### AI-Powered Diagnostics (Programmatic)

```python
from splunk_soar import SoarClient, ContainerDiagnostics

# Initialize client in read-only mode (safe for diagnostics)
client = SoarClient(
    url='https://your-soar-instance.com',
    token='your-token',
    verify=False,
    read_only=True
)

# Get comprehensive diagnostics
diag = ContainerDiagnostics(client)
diagnostics = diag.get_complete_container_diagnostics(
    container_id=123,
    last_batch_only=True  # Only analyze most recent runs
)

# Analyze with AI
result = diag.analyze_with_ai(
    diagnostics=diagnostics,
    ai_provider='grok',
    api_key='your-grok-api-key',
    custom_prompt='Focus on playbook failures and suggest fixes'
)

if result['success']:
    print(result['analysis'])
```

### Playbook Operations

```python
# List available playbooks
playbooks = client.playbooks.list_playbooks()

# Run a playbook
run = client.playbooks.run(
    container_id=123,
    playbook_name='investigate_ip'
)

# Get playbook source code
source = client.playbooks.get_playbook_python_source(playbook_id=45)
```

### Custom Functions

```python
# List custom functions
functions = client.custom_functions.list()

# Get custom function details and source code
func = client.custom_functions.get(function_id=12)
```

---

## 🔧 AI Provider Configuration

### Grok (Recommended - Fast & Cheap)
```bash
AI_PROVIDER=grok
GROK_API_KEY=your-key
GROK_MODEL=grok-4-fast-reasoning  # 2M token context, very fast
```

### Google Gemini
```bash
AI_PROVIDER=gemini
GEMINI_API_KEY=your-key
GEMINI_MODEL=gemini-pro  # optional
```

### OpenAI
```bash
AI_PROVIDER=openai
OPENAI_API_KEY=your-key
OPENAI_MODEL=gpt-4  # optional
```

### Anthropic Claude
```bash
AI_PROVIDER=anthropic
ANTHROPIC_API_KEY=your-key
ANTHROPIC_MODEL=claude-3-opus-20240229  # optional
```

---

## 🔒 Security

- ✅ **Read-Only Mode**: Web server always uses read-only SOAR client
- ✅ **Environment Variables**: API keys stored in `.env` (gitignored)
- ✅ **No Data Storage**: Analysis results not saved on server
- ✅ **Local Deployment**: Runs on localhost by default

---

## 📖 API Endpoints Reference

### Web Server Endpoints

#### POST /analyze
Analyze a container with AI.

**Request:**
```json
{
  "container_id": 123,
  "ai_provider": "grok",
  "last_batch_only": true,
  "custom_prompt": "Focus on timeout issues",
  "continue_conversation": false
}
```

**Response:**
```json
{
  "success": true,
  "analysis": "AI analysis text...",
  "provider": "grok",
  "model": "grok-4-fast-reasoning",
  "conversation_id": "conv_abc123",
  "cost": {
    "total_tokens": 15000,
    "total_cost": 0.0045,
    "formatted_cost": "$0.004500"
  }
}
```

#### GET /health
Health check endpoint.

---

## 🛠️ Development

### Running Tests

```bash
python -m pytest tests/ -v
```

### Project Structure

```
splunk_soar_rest/
├── src/splunk_soar/          # Main Python package
│   ├── client.py             # SOAR client
│   ├── diagnostics.py        # AI diagnostics engine
│   ├── cost_tracker.py       # Cost tracking
│   ├── conversation_manager.py
│   └── endpoints/            # API endpoint modules
├── web_gui/                  # Web interface
│   ├── index.html
│   ├── app.js
│   └── styles.css
├── web_server.py             # Flask web server
├── tests/                    # Unit tests
└── .env.example              # Configuration template
```

---

## 🚢 Production Deployment

For production, use a WSGI server like Gunicorn:

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 web_server:app
```

**Important for Production:**
- Set `SOAR_VERIFY_SSL=true`
- Use strong authentication tokens
- Consider adding rate limiting
- Run behind a reverse proxy (nginx/Apache)

---

## 🐛 Troubleshooting

### Server won't start
```bash
# Ensure Flask is installed
pip install flask

# Check if .env file exists
ls .env
```

### "API key not set" error
Edit `.env` and add your API key:
```bash
GROK_API_KEY=your-actual-key-here
```

### Connection refused
Make sure the server is running:
```bash
python web_server.py
```

---

## 📝 License

MIT License - see LICENSE file for details

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

---

## 📧 Support

For issues or questions, please open an issue on the repository.

// SOAR AI Diagnostics - Enhanced JavaScript
// Handles markdown rendering, code copying, and conversation management

// Initialize markdown renderer
const md = window.markdownit({
    html: true,
    linkify: true,
    typographer: true,
    highlight: function (str, lang) {
        if (lang && hljs.getLanguage(lang)) {
            try {
                return hljs.highlight(str, { language: lang }).value;
            } catch (__) { }
        }
        return '';
    }
});

// Global state
let currentConversationId = null;
let conversations = [];

// DOM elements
const sidebar = document.getElementById('sidebar');
const sidebarToggle = document.getElementById('sidebarToggle');
const newConversationBtn = document.getElementById('newConversationBtn');
const conversationsList = document.getElementById('conversationsList');
const messagesContainer = document.getElementById('messagesContainer');
const analyzeBtn = document.getElementById('analyzeBtn');
const containerIdInput = document.getElementById('containerId');
const aiProviderSelect = document.getElementById('aiProvider');
const lastBatchOnlyCheckbox = document.getElementById('lastBatchOnly');
const continueConversationCheckbox = document.getElementById('continueConversation');
const customPromptTextarea = document.getElementById('customPrompt');
const conversationTitle = document.getElementById('conversationTitle');
const sessionCost = document.getElementById('sessionCost');
const tokenValue = document.getElementById('tokenValue');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadConversations();
    setupEventListeners();
});

function setupEventListeners() {
    sidebarToggle.addEventListener('click', () => {
        sidebar.classList.toggle('open');
    });

    newConversationBtn.addEventListener('click', createNewConversation);
    analyzeBtn.addEventListener('click', analyzeContainer);

    // Mode switching
    const containerTab = document.getElementById('containerTab');
    const playbookTab = document.getElementById('playbookTab');
    const containerMode = document.getElementById('containerMode');
    const playbookMode = document.getElementById('playbookMode');
    const analyzePlaybookBtn = document.getElementById('analyzePlaybookBtn');

    containerTab.addEventListener('click', () => {
        containerTab.classList.add('active');
        playbookTab.classList.remove('active');
        containerMode.classList.remove('hidden');
        playbookMode.classList.add('hidden');
    });

    playbookTab.addEventListener('click', () => {
        playbookTab.classList.add('active');
        containerTab.classList.remove('active');
        playbookMode.classList.remove('hidden');
        containerMode.classList.add('hidden');
    });

    // Playbook analyzer
    analyzePlaybookBtn.addEventListener('click', analyzePlaybook);

    // Enter key in container ID
    containerIdInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') analyzeContainer();
    });

    // Enter key in playbook identifier
    const playbookIdentifierInput = document.getElementById('playbookIdentifier');
    playbookIdentifierInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') analyzePlaybook();
    });
}

async function loadConversations() {
    try {
        const response = await fetch('/conversations');
        const data = await response.json();

        if (data.success) {
            conversations = data.conversations;
            renderConversations();
        }
    } catch (error) {
        console.error('Failed to load conversations:', error);
    }
}

function renderConversations() {
    conversationsList.innerHTML = '';

    conversations.forEach(conv => {
        const item = document.createElement('div');
        item.className = 'conversation-item';
        if (conv.id === currentConversationId) {
            item.classList.add('active');
        }

        item.innerHTML = `
            <div class="conversation-title">${conv.title}</div>
            <div class="conversation-meta">
                ${conv.message_count} messages • ${conv.formatted_total_cost || '$0.00'}
            </div>
        `;

        item.addEventListener('click', () => loadConversation(conv.id));
        conversationsList.appendChild(item);
    });
}

async function createNewConversation() {
    try {
        const response = await fetch('/conversation/new', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({})
        });

        const data = await response.json();

        if (data.success) {
            currentConversationId = data.conversation_id;
            await loadConversations();
            clearMessages();
            conversationTitle.textContent = 'New Conversation';
            sessionCost.textContent = '$0.00';
            tokenValue.textContent = '0';
            continueConversationCheckbox.checked = false;
        }
    } catch (error) {
        console.error('Failed to create conversation:', error);
    }
}

async function loadConversation(convId) {
    try {
        const response = await fetch(`/conversation/${convId}`);
        const data = await response.json();

        if (data.success) {
            currentConversationId = convId;
            const conv = data.conversation;

            conversationTitle.textContent = conv.title;
            sessionCost.textContent = formatCost(conv.total_cost);
            tokenValue.textContent = conv.total_tokens.toLocaleString();

            clearMessages();
            conv.messages.forEach(msg => {
                addMessage(msg.role, msg.content, msg);
            });

            renderConversations();
            continueConversationCheckbox.checked = true;
        }
    } catch (error) {
        console.error('Failed to load conversation:', error);
    }
}

function clearMessages() {
    messagesContainer.innerHTML = `
        <div class="welcome-message">
            <h2>👋 Welcome to SOAR AI Diagnostics</h2>
            <p>Analyze SOAR containers with AI-powered insights</p>
            <ul>
                <li>Enter a container ID to analyze</li>
                <li>AI will identify issues and suggest fixes</li>
                <li>Continue conversations for iterative debugging</li>
                <li>Track costs and token usage in real-time</li>
            </ul>
        </div>
    `;
}

async function analyzeContainer() {
    const containerId = containerIdInput.value;

    if (!containerId) {
        alert('Please enter a container ID');
        return;
    }

    // Disable button
    analyzeBtn.disabled = true;
    const agenticMode = document.getElementById('agenticMode').checked;
    analyzeBtn.textContent = agenticMode ? '⏳ Investigating...' : '⏳ Analyzing...';

    // Add user message
    const customPrompt = customPromptTextarea.value;
    const userMessage = customPrompt || `Analyze container ${containerId} for issues and suggest fixes.`;
    addMessage('user', userMessage);

    // Show loading
    const loadingId = showLoading(agenticMode);

    try {
        const response = await fetch('/analyze', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                container_id: parseInt(containerId),
                ai_provider: aiProviderSelect.value,
                last_batch_only: lastBatchOnlyCheckbox.checked,
                custom_prompt: customPrompt || null,
                conversation_id: currentConversationId,
                continue_conversation: continueConversationCheckbox.checked,
                agentic_mode: agenticMode
            })
        });

        const data = await response.json();

        removeLoading(loadingId);

        if (data.success) {
            // Update conversation ID
            currentConversationId = data.conversation_id;

            // Add AI response
            addMessage('assistant', data.analysis, {
                cost: data.cost,
                conversation: data.conversation,
                model: data.model
            });

            // Update cost and token displays
            sessionCost.textContent = data.conversation.formatted_total_cost;
            tokenValue.textContent = data.conversation.total_tokens.toLocaleString();

            // Update conversation title if needed
            if (conversationTitle.textContent === 'New Conversation') {
                conversationTitle.textContent = `Container ${containerId}`;
            }

            // Reload conversations list
            await loadConversations();

            // Enable continue conversation
            continueConversationCheckbox.checked = true;
        } else {
            addMessage('assistant', `❌ Error: ${data.error}`);
        }
    } catch (error) {
        removeLoading(loadingId);
        addMessage('assistant', `❌ Network Error: ${error.message}`);
    } finally {
        analyzeBtn.disabled = false;
        analyzeBtn.textContent = '🚀 Analyze with AI';
    }
}

async function analyzePlaybook() {
    const playbookIdentifier = document.getElementById('playbookIdentifier').value.trim();
    const runLimit = parseInt(document.getElementById('runLimit').value) || 10;
    const aiProvider = document.getElementById('playbookAiProvider').value;
    const customPrompt = document.getElementById('playbookCustomPrompt').value.trim();
    const agenticMode = document.getElementById('playbookAgenticMode').checked;

    if (!playbookIdentifier) {
        alert('Please enter a playbook name or ID');
        return;
    }

    // Disable button
    const analyzePlaybookBtn = document.getElementById('analyzePlaybookBtn');
    analyzePlaybookBtn.disabled = true;
    analyzePlaybookBtn.textContent = agenticMode ? '🔍 Investigating...' : '🔍 Analyzing...';

    // Add user message
    addMessage('user', `Analyze playbook: ${playbookIdentifier} (${runLimit} runs)`);

    // Show loading
    const loadingId = showLoading(agenticMode);

    try {
        const response = await fetch('/analyze_playbook', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                playbook_identifier: playbookIdentifier,
                run_limit: runLimit,
                ai_provider: aiProvider,
                custom_prompt: customPrompt || null,
                conversation_id: currentConversationId,
                continue_conversation: !!currentConversationId,
                agentic_mode: agenticMode
            })
        });

        const data = await response.json();

        removeLoading(loadingId);

        if (data.success) {
            // Update conversation ID
            currentConversationId = data.conversation_id;

            // Format analysis with statistics
            let analysisText = data.analysis;

            if (data.playbook_info) {
                analysisText = `**Playbook:** ${data.playbook_info.name} (ID: ${data.playbook_info.id})\n\n` + analysisText;
            }

            if (data.statistics) {
                const stats = data.statistics;
                analysisText = `**Statistics:**\n- Total Runs: ${stats.total_runs}\n- Success Rate: ${stats.success_rate}%\n- Avg Duration: ${stats.avg_duration}s\n\n` + analysisText;
            }

            // Add AI response
            addMessage('assistant', analysisText, {
                cost: data.cost,
                conversation: data.conversation,
                model: data.model
            });

            // Update cost display
            sessionCost.textContent = data.conversation.formatted_total_cost;
            tokenValue.textContent = data.conversation.total_tokens.toLocaleString();

            // Update conversation title
            if (conversationTitle.textContent === 'New Conversation') {
                conversationTitle.textContent = `Playbook: ${data.playbook_info?.name || playbookIdentifier}`;
            }

            // Reload conversations
            await loadConversations();
        } else {
            addMessage('assistant', `❌ Error: ${data.error}`);
        }
    } catch (error) {
        removeLoading(loadingId);
        addMessage('assistant', `❌ Network Error: ${error.message}`);
    } finally {
        // Re-enable button
        analyzePlaybookBtn.disabled = false;
        analyzePlaybookBtn.textContent = '🚀 Analyze Playbook';
    }
}

function addMessage(role, content, metadata = {}) {
    // Remove welcome message if present
    const welcome = messagesContainer.querySelector('.welcome-message');
    if (welcome) welcome.remove();

    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}`;

    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.textContent = role === 'user' ? '👤' : '🤖';

    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';

    // Render markdown for assistant messages
    if (role === 'assistant') {
        const rendered = md.render(content);
        contentDiv.innerHTML = rendered;

        // Add copy buttons to code blocks
        addCopyButtons(contentDiv);
    } else {
        contentDiv.textContent = content;
    }

    messageDiv.appendChild(avatar);
    messageDiv.appendChild(contentDiv);

    // Add metadata (cost, tokens, etc.)
    if (metadata.cost) {
        const metaDiv = document.createElement('div');
        metaDiv.className = 'message-meta';
        metaDiv.innerHTML = `
            <span class="cost-badge">${metadata.cost.formatted_cost}</span>
            <span>${metadata.cost.total_tokens.toLocaleString()} tokens</span>
            <span>${metadata.model}</span>
        `;
        contentDiv.appendChild(metaDiv);
    }

    messagesContainer.appendChild(messageDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function addCopyButtons(container) {
    const codeBlocks = container.querySelectorAll('pre code');

    codeBlocks.forEach(block => {
        const wrapper = document.createElement('div');
        wrapper.className = 'code-block-wrapper';

        const copyBtn = document.createElement('button');
        copyBtn.className = 'copy-button';
        copyBtn.textContent = '📋 Copy';

        copyBtn.addEventListener('click', () => {
            const code = block.textContent;
            navigator.clipboard.writeText(code).then(() => {
                copyBtn.textContent = '✅ Copied!';
                copyBtn.classList.add('copied');
                setTimeout(() => {
                    copyBtn.textContent = '📋 Copy';
                    copyBtn.classList.remove('copied');
                }, 2000);
            });
        });

        block.parentNode.parentNode.insertBefore(wrapper, block.parentNode);
        wrapper.appendChild(block.parentNode);
        wrapper.appendChild(copyBtn);
    });
}

function showLoading(agenticMode = false) {
    const loadingDiv = document.createElement('div');
    loadingDiv.className = 'loading-message';
    loadingDiv.id = 'loading-' + Date.now();

    const message = agenticMode
        ? 'AI is investigating... Making API calls to gather information. This may take 30-60 seconds.'
        : 'Analyzing container with AI... This may take 10-30 seconds.';

    loadingDiv.innerHTML = `
        <div class="spinner"></div>
        <span>${message}</span>
    `;
    messagesContainer.appendChild(loadingDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
    return loadingDiv.id;
}

function removeLoading(loadingId) {
    const loading = document.getElementById(loadingId);
    if (loading) loading.remove();
}

function formatCost(cost) {
    if (cost < 0.01) return `$${cost.toFixed(6)}`;
    if (cost < 1.00) return `$${cost.toFixed(4)}`;
    return `$${cost.toFixed(2)}`;
}

/**
 * AI Agent – Frontend Logic
 * Handles chat interactions, tool call rendering, and UI state.
 */

// ---- DOM Elements ----
const chatMessages     = document.getElementById('chat-messages');
const messageInput     = document.getElementById('message-input');
const sendBtn          = document.getElementById('btn-send');
const resetBtn         = document.getElementById('btn-reset');
const toolsToggleBtn   = document.getElementById('btn-tools-toggle');
const toolsSidebar     = document.getElementById('tools-sidebar');
const toolActivity     = document.getElementById('tool-activity');
const toolCountBadge   = document.getElementById('tool-count');
const availableTools   = document.getElementById('available-tools');

let totalToolCalls = 0;
let isProcessing   = false;

// ---- Initialisation ----
document.addEventListener('DOMContentLoaded', () => {
    loadAvailableTools();
    setupEventListeners();
    autoResizeTextarea();
});

function setupEventListeners() {
    sendBtn.addEventListener('click', sendMessage);

    messageInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    messageInput.addEventListener('input', autoResizeTextarea);

    resetBtn.addEventListener('click', resetConversation);

    toolsToggleBtn.addEventListener('click', () => {
        toolsSidebar.classList.toggle('collapsed');
        toolsToggleBtn.classList.toggle('active');
    });

    // Quick prompts
    document.querySelectorAll('.quick-prompt').forEach(btn => {
        btn.addEventListener('click', () => {
            messageInput.value = btn.dataset.prompt;
            autoResizeTextarea();
            sendMessage();
        });
    });
}

function autoResizeTextarea() {
    messageInput.style.height = 'auto';
    messageInput.style.height = Math.min(messageInput.scrollHeight, 150) + 'px';
}

// ---- API Calls ----
async function sendMessage() {
    const text = messageInput.value.trim();
    if (!text || isProcessing) return;

    isProcessing = true;
    sendBtn.disabled = true;

    // Remove welcome screen
    const welcome = document.querySelector('.welcome-screen');
    if (welcome) welcome.remove();

    // Add user message bubble
    addMessage('user', text);
    messageInput.value = '';
    autoResizeTextarea();

    // Show thinking indicator
    const thinkingEl = addThinkingIndicator();

    try {
        const res = await fetch('/api/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: text }),
        });

        if (!res.ok) {
            const err = await res.json().catch(() => ({}));
            throw new Error(err.error || `Server error (${res.status})`);
        }

        const data = await res.json();

        // Remove thinking indicator
        thinkingEl.remove();

        // Render tool calls in sidebar
        if (data.tool_calls && data.tool_calls.length > 0) {
            data.tool_calls.forEach(addToolCallCard);
        }

        // Add agent message
        addMessage('agent', data.response, data.tool_calls);

    } catch (err) {
        thinkingEl.remove();
        addMessage('agent', `⚠️ **Error:** ${err.message}`);
    } finally {
        isProcessing = false;
        sendBtn.disabled = false;
        messageInput.focus();
    }
}

async function resetConversation() {
    try {
        await fetch('/api/reset', { method: 'POST' });
    } catch (_) {}

    // Clear UI
    chatMessages.innerHTML = '';
    totalToolCalls = 0;
    toolCountBadge.textContent = '0 calls';
    toolActivity.innerHTML = `
        <div class="empty-tools">
            <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" opacity="0.4">
                <path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/>
            </svg>
            <p>No tool calls yet</p>
            <span>Tool activity will appear here as the agent works</span>
        </div>`;

    // Re-add welcome screen
    chatMessages.innerHTML = `
        <div class="welcome-screen">
            <div class="welcome-icon">
                <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="url(#gradient)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
                    <defs>
                        <linearGradient id="gradient" x1="0%" y1="0%" x2="100%" y2="100%">
                            <stop offset="0%" style="stop-color:#818cf8"/>
                            <stop offset="100%" style="stop-color:#c084fc"/>
                        </linearGradient>
                    </defs>
                    <path d="M12 2a4 4 0 0 1 4 4v1a3 3 0 0 1 3 3v1a2 2 0 0 1 2 2v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4a2 2 0 0 1 2-2v-1a3 3 0 0 1 3-3V6a4 4 0 0 1 4-4z"/>
                    <circle cx="9" cy="14" r="1"/>
                    <circle cx="15" cy="14" r="1"/>
                </svg>
            </div>
            <h2>Hello! I'm your AI Agent</h2>
            <p>I can search the web, do math, check weather, look up Wikipedia, and more. Try asking me something!</p>
            <div class="quick-prompts">
                <button class="quick-prompt" data-prompt="What's the weather in Tokyo?">🌤️ Weather in Tokyo</button>
                <button class="quick-prompt" data-prompt="Calculate 2^10 * 3.14">🔢 Calculate 2^10 × 3.14</button>
                <button class="quick-prompt" data-prompt="Tell me about the Apollo 11 mission">🚀 Apollo 11 mission</button>
                <button class="quick-prompt" data-prompt="Search for the latest AI news">🔍 Latest AI news</button>
            </div>
        </div>`;

    // Re-attach quick prompt listeners
    document.querySelectorAll('.quick-prompt').forEach(btn => {
        btn.addEventListener('click', () => {
            messageInput.value = btn.dataset.prompt;
            autoResizeTextarea();
            sendMessage();
        });
    });
}

async function loadAvailableTools() {
    try {
        const res = await fetch('/api/tools');
        const data = await res.json();

        const iconMap = {
            calculator:        '🔢',
            web_search:        '🔍',
            get_weather:       '🌤️',
            get_datetime:      '🕒',
            wikipedia_search:  '📖',
        };

        availableTools.innerHTML = data.tools.map(t => `
            <div class="available-tool" title="${escapeHtml(t.description)}">
                <span class="tool-icon">${iconMap[t.name] || '🔧'}</span>
                <span class="tool-label">${t.name}</span>
            </div>
        `).join('');
    } catch (err) {
        availableTools.innerHTML = '<p style="color:var(--text-muted);font-size:0.8rem;">Could not load tools</p>';
    }
}

// ---- UI Helpers ----
function addMessage(role, text, toolCalls) {
    const wrapper = document.createElement('div');
    wrapper.className = `message ${role}`;

    if (role === 'user') {
        wrapper.innerHTML = `
            <div class="message-bubble">${escapeHtml(text)}</div>
        `;
    } else {
        let traceHtml = '';
        if (toolCalls && toolCalls.length > 0) {
            const items = toolCalls.map(tc =>
                `<div class="trace-item">
                    <span>⚡</span>
                    <span class="tool-name">${tc.tool}</span>
                    <span>→ ${escapeHtml(truncate(JSON.stringify(tc.arguments), 60))}</span>
                </div>`
            ).join('');
            traceHtml = `
                <div class="tool-trace-inline">
                    <div class="trace-label">🔧 Tools Used (${toolCalls.length})</div>
                    ${items}
                </div>`;
        }

        wrapper.innerHTML = `
            <div class="message-avatar">🤖</div>
            <div class="message-content-wrapper">
                <div class="message-bubble">${formatMarkdown(text)}</div>
                ${traceHtml}
            </div>
        `;
    }

    chatMessages.appendChild(wrapper);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function addThinkingIndicator() {
    const el = document.createElement('div');
    el.className = 'message agent';
    el.innerHTML = `
        <div class="message-avatar">🤖</div>
        <div class="thinking-indicator">
            <div class="thinking-dots">
                <span></span><span></span><span></span>
            </div>
            <span class="thinking-text">Thinking & using tools...</span>
        </div>
    `;
    chatMessages.appendChild(el);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    return el;
}

function addToolCallCard(tc) {
    // Remove empty state
    const empty = toolActivity.querySelector('.empty-tools');
    if (empty) empty.remove();

    totalToolCalls++;
    toolCountBadge.textContent = `${totalToolCalls} call${totalToolCalls !== 1 ? 's' : ''}`;

    const card = document.createElement('div');
    card.className = 'tool-call-card';
    card.innerHTML = `
        <div class="tool-header">
            <span class="tool-name">${tc.tool}</span>
            <span class="iteration">Step ${tc.iteration}</span>
        </div>
        <div class="tool-args">${escapeHtml(JSON.stringify(tc.arguments, null, 1))}</div>
        <div class="tool-result">${escapeHtml(truncate(tc.result, 200))}</div>
        <div style="margin-top:6px;">
            <span class="status-badge success">✓ Done</span>
        </div>
    `;
    toolActivity.prepend(card);
}

// ---- Formatting ----
function formatMarkdown(text) {
    if (!text) return '';
    // Very basic markdown rendering
    return text
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.+?)\*/g, '<em>$1</em>')
        .replace(/`(.+?)`/g, '<code>$1</code>')
        .replace(/\n/g, '<br>');
}

function escapeHtml(str) {
    if (!str) return '';
    return String(str)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;');
}

function truncate(str, len) {
    if (!str) return '';
    return str.length > len ? str.slice(0, len) + '…' : str;
}

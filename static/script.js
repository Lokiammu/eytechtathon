// API Configuration
const API_BASE_URL = 'http://127.0.0.1:8000';

// Session Management
let sessionId = null;
let isWaitingForResponse = false;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    console.log('Chat UI Loaded');
    loadSessionFromStorage();
    updateSessionDisplay();
});

// Load session from localStorage
function loadSessionFromStorage() {
    const stored = localStorage.getItem('chatSessionId');
    if (stored) {
        sessionId = stored;
        console.log('Loaded session:', sessionId);
    }
}

// Save session to localStorage
function saveSessionToStorage() {
    if (sessionId) {
        localStorage.setItem('chatSessionId', sessionId);
    }
}

// Update session display
function updateSessionDisplay() {
    const statusEl = document.getElementById('session-status');
    if (sessionId) {
        statusEl.textContent = `Session: ${sessionId.substring(0, 8)}...`;
        statusEl.style.color = '#90EE90';
    } else {
        statusEl.textContent = 'Session: Not started';
        statusEl.style.color = '#ffffff';
    }
}

// Handle Enter key
function handleKeyPress(event) {
    if (event.key === 'Enter' && !isWaitingForResponse) {
        sendMessage();
    }
}

// Send Message
async function sendMessage() {
    const input = document.getElementById('messageInput');
    const message = input.value.trim();

    if (!message || isWaitingForResponse) return;

    // Clear input
    input.value = '';

    // Hide welcome message if exists
    const welcomeMsg = document.querySelector('.welcome-message');
    if (welcomeMsg) {
        welcomeMsg.remove();
    }

    // Add user message to chat
    addMessage(message, 'user');

    // Show typing indicator
    showTypingIndicator();

    // Disable send button
    isWaitingForResponse = true;
    document.getElementById('sendBtn').disabled = true;

    try {
        const startTime = Date.now();

        // Call API
        const response = await fetch(`${API_BASE_URL}/chat/message`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                ...(sessionId && { 'X-Session-ID': sessionId })
            },
            body: JSON.stringify({
                message: message,
                user_id: null
            })
        });

        const endTime = Date.now();
        const responseTime = endTime - startTime;

        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }

        const data = await response.json();

        // Save session ID
        if (data.session_id && !sessionId) {
            sessionId = data.session_id;
            saveSessionToStorage();
            updateSessionDisplay();
        }

        // Remove typing indicator
        removeTypingIndicator();

        // Add bot response
        addMessage(data.bot_response, 'bot');

        // Update debug info
        updateDebugInfo(data, responseTime);

    } catch (error) {
        console.error('Error:', error);
        removeTypingIndicator();
        addErrorMessage(`Error: ${error.message}. Make sure the server is running on ${API_BASE_URL}`);
    } finally {
        isWaitingForResponse = false;
        document.getElementById('sendBtn').disabled = false;
        input.focus();
    }
}

// Add message to chat
function addMessage(text, sender) {
    const chatContainer = document.getElementById('chatContainer');

    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}`;

    const bubble = document.createElement('div');
    bubble.className = 'message-bubble';
    bubble.textContent = text;

    const time = document.createElement('div');
    time.className = 'message-time';
    time.textContent = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

    bubble.appendChild(time);
    messageDiv.appendChild(bubble);
    chatContainer.appendChild(messageDiv);

    // Scroll to bottom
    chatContainer.scrollTop = chatContainer.scrollHeight;
}

// Add error message
function addErrorMessage(text) {
    const chatContainer = document.getElementById('chatContainer');

    const errorDiv = document.createElement('div');
    errorDiv.className = 'error-message';
    errorDiv.textContent = text;

    chatContainer.appendChild(errorDiv);
    chatContainer.scrollTop = chatContainer.scrollHeight;
}

// Show typing indicator
function showTypingIndicator() {
    const chatContainer = document.getElementById('chatContainer');

    const typingDiv = document.createElement('div');
    typingDiv.className = 'message bot';
    typingDiv.id = 'typingIndicator';

    const indicator = document.createElement('div');
    indicator.className = 'typing-indicator';
    indicator.innerHTML = '<span></span><span></span><span></span>';

    typingDiv.appendChild(indicator);
    chatContainer.appendChild(typingDiv);
    chatContainer.scrollTop = chatContainer.scrollHeight;
}

// Remove typing indicator
function removeTypingIndicator() {
    const indicator = document.getElementById('typingIndicator');
    if (indicator) {
        indicator.remove();
    }
}

// Clear session
async function clearSession() {
    if (!confirm('Are you sure you want to clear the session and start over?')) {
        return;
    }

    try {
        if (sessionId) {
            await fetch(`${API_BASE_URL}/chat/session`, {
                method: 'DELETE',
                headers: {
                    'X-Session-ID': sessionId
                }
            });
        }
    } catch (error) {
        console.error('Error clearing session:', error);
    }

    // Clear local data
    sessionId = null;
    localStorage.removeItem('chatSessionId');

    // Reload page
    location.reload();
}

// Toggle debug panel
function toggleDebug() {
    const debugInfo = document.getElementById('debugInfo');
    if (debugInfo.style.display === 'none') {
        debugInfo.style.display = 'block';
    } else {
        debugInfo.style.display = 'none';
    }
}

// Update debug info
function updateDebugInfo(data, responseTime) {
    document.getElementById('debugSessionId').textContent = data.session_id || '-';
    document.getElementById('debugLocation').textContent = data.requires_location ? 'Not set' : 'Set';
    document.getElementById('debugCart').textContent = data.cart_items || 0;
    document.getElementById('debugTime').textContent = `${responseTime}ms`;

    // Try to get more info from chat history
    fetchDebugDetails();
}

// Fetch additional debug details
async function fetchDebugDetails() {
    if (!sessionId) return;

    try {
        const response = await fetch(`${API_BASE_URL}/chat/history`, {
            headers: {
                'X-Session-ID': sessionId
            }
        });

        if (response.ok) {
            const data = await response.json();
            if (data.location) {
                const locationText = data.location.pin_code
                    ? `${data.location.pin_code} (${data.location.store || 'Unknown store'})`
                    : 'Not set';
                document.getElementById('debugLocation').textContent = locationText;
                document.getElementById('debugStore').textContent = data.location.store || '-';
            }
        }
    } catch (error) {
        console.error('Error fetching debug details:', error);
    }
}

// Quick action buttons (optional - can add later)
function sendQuickMessage(message) {
    document.getElementById('messageInput').value = message;
    sendMessage();
}

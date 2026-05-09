/**
 * JARVIS AI Assistant — Main Application Logic
 * Handles chat, voice recognition, commands, and UI interactions.
 */

const API_BASE = window.location.origin;
let commandCount = 0;
let isListening = false;
let recognition = null;
let speechSynthesis = window.speechSynthesis;

// ============================================================
// BOOT SEQUENCE
// ============================================================
document.addEventListener('DOMContentLoaded', () => {
    const bootMessages = [
        'Initializing neural networks...',
        'Loading language models...',
        'Calibrating voice recognition...',
        'Connecting to AI engine...',
        'Running diagnostics...',
        'All systems operational.'
    ];

    const bootStatus = document.querySelector('.boot-status');
    let msgIndex = 0;

    const bootInterval = setInterval(() => {
        if (msgIndex < bootMessages.length) {
            if (bootStatus) bootStatus.textContent = bootMessages[msgIndex];
            msgIndex++;
        }
    }, 400);

    setTimeout(() => {
        clearInterval(bootInterval);
        const bootScreen = document.getElementById('boot-screen');
        const app = document.getElementById('app');
        if (bootScreen) {
            bootScreen.style.opacity = '0';
            bootScreen.style.transition = 'opacity 0.5s ease';
        }
        setTimeout(() => {
            if (bootScreen) bootScreen.style.display = 'none';
            if (app) app.classList.remove('hidden');
            initApp();
        }, 500);
    }, 2800);
});

// ============================================================
// APP INITIALIZATION
// ============================================================
function initApp() {
    updateClock();
    setInterval(updateClock, 1000);
    checkServerStatus();
    initVoiceRecognition();
    bindEvents();
    console.log('%c🤖 JARVIS AI Online', 'color: #00d4ff; font-size: 16px; font-weight: bold;');
}

function updateClock() {
    const now = new Date();
    const el = document.getElementById('clock');
    if (el) el.textContent = now.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', hour12: true });
}

async function checkServerStatus() {
    const aiEl = document.getElementById('ai-status');
    try {
        const res = await fetch(`${API_BASE}/api/status`);
        const data = await res.json();
        if (aiEl) aiEl.textContent = data.ai_engine === 'configured' ? 'GEMINI' : 'DEMO';
        showToast(`JARVIS Online • AI: ${data.ai_engine}`, 'success');
    } catch {
        if (aiEl) aiEl.textContent = 'OFFLINE';
        showToast('Cannot connect to JARVIS backend', 'error');
    }
}

// ============================================================
// EVENT BINDINGS
// ============================================================
function bindEvents() {
    const input = document.getElementById('chat-input');
    const sendBtn = document.getElementById('btn-send');
    const voiceBtn = document.getElementById('btn-voice');
    const clearBtn = document.getElementById('btn-clear');
    const fullscreenBtn = document.getElementById('btn-fullscreen');

    if (input) {
        input.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                sendMessage();
            }
        });
    }

    if (sendBtn) sendBtn.addEventListener('click', sendMessage);
    if (voiceBtn) voiceBtn.addEventListener('click', toggleVoice);

    if (clearBtn) {
        clearBtn.addEventListener('click', () => {
            clearChat();
            showToast('Chat cleared', 'info');
        });
    }

    if (fullscreenBtn) {
        fullscreenBtn.addEventListener('click', () => {
            if (!document.fullscreenElement) {
                document.documentElement.requestFullscreen();
            } else {
                document.exitFullscreen();
            }
        });
    }

    // Quick action buttons
    document.querySelectorAll('.action-btn, .suggestion-chip').forEach(btn => {
        btn.addEventListener('click', () => {
            const cmd = btn.dataset.cmd;
            if (cmd) {
                if (input) input.value = cmd;
                sendMessage();
            }
        });
    });

    // Device toggles
    const toggleFlash = document.querySelector('#toggle-flash input');
    if (toggleFlash) {
        toggleFlash.addEventListener('change', () => {
            sendCommand(toggleFlash.checked ? 'Turn on flashlight' : 'Turn off flashlight');
        });
    }

    const toggleWifi = document.querySelector('#toggle-wifi input');
    if (toggleWifi) {
        toggleWifi.addEventListener('change', () => {
            sendCommand(toggleWifi.checked ? 'Turn on wifi' : 'Turn off wifi');
        });
    }

    const toggleBt = document.querySelector('#toggle-bt input');
    if (toggleBt) {
        toggleBt.addEventListener('change', () => {
            sendCommand(toggleBt.checked ? 'Turn on bluetooth' : 'Turn off bluetooth');
        });
    }

    const volSlider = document.getElementById('volume-slider');
    if (volSlider) {
        let volTimeout;
        volSlider.addEventListener('input', () => {
            clearTimeout(volTimeout);
            volTimeout = setTimeout(() => {
                sendCommand(`Set volume to ${volSlider.value}`);
            }, 500);
        });
    }
}

// ============================================================
// MESSAGE HANDLING
// ============================================================
async function sendMessage() {
    const input = document.getElementById('chat-input');
    const text = input ? input.value.trim() : '';
    if (!text) return;

    if (input) input.value = '';
    addMessage(text, 'user');
    commandCount++;
    updateCommandCount();

    // Remove welcome message
    const welcome = document.querySelector('.welcome-message');
    if (welcome) welcome.remove();

    showTypingIndicator();

    try {
        const res = await fetch(`${API_BASE}/api/command`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ command: text })
        });
        const data = await res.json();

        removeTypingIndicator();

        const result = data.result || {};
        const message = result.message || 'Command processed.';
        addMessage(message, 'jarvis');

        // Handle URL opening
        if (result.open_url && result.url) {
            window.open(result.url, '_blank');
            showToast('Opening in new tab...', 'info');
        }

        // Speak response
        speak(stripMarkdown(message));

    } catch (err) {
        removeTypingIndicator();
        addMessage("I'm having trouble connecting to my backend server. Please make sure it's running.", 'jarvis');
        console.error('API Error:', err);
    }
}

async function sendCommand(cmd) {
    try {
        const res = await fetch(`${API_BASE}/api/command`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ command: cmd })
        });
        const data = await res.json();
        const message = data.result?.message || 'Done!';
        showToast(stripMarkdown(message), 'success');
    } catch {
        showToast('Command failed', 'error');
    }
}

// ============================================================
// CHAT UI
// ============================================================
function addMessage(text, sender) {
    const container = document.getElementById('chat-messages');
    if (!container) return;

    const now = new Date();
    const time = now.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });

    const div = document.createElement('div');
    div.className = `message ${sender}`;

    const avatar = sender === 'jarvis' ? '🤖' : '👤';
    const formattedText = formatMessage(text);

    div.innerHTML = `
        <div class="message-avatar">${avatar}</div>
        <div>
            <div class="message-bubble">${formattedText}</div>
            <div class="message-time">${time}</div>
        </div>
    `;

    container.appendChild(div);
    container.scrollTop = container.scrollHeight;
}

function formatMessage(text) {
    // Convert markdown-like formatting to HTML
    return text
        .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.+?)\*/g, '<em>$1</em>')
        .replace(/`(.+?)`/g, '<code>$1</code>')
        .replace(/\n/g, '<br>')
        .replace(/•/g, '<br>•');
}

function stripMarkdown(text) {
    return text.replace(/\*\*/g, '').replace(/\*/g, '').replace(/`/g, '').replace(/#/g, '');
}

function showTypingIndicator() {
    const container = document.getElementById('chat-messages');
    if (!container) return;
    const div = document.createElement('div');
    div.className = 'message jarvis';
    div.id = 'typing-msg';
    div.innerHTML = `
        <div class="message-avatar">🤖</div>
        <div class="message-bubble">
            <div class="typing-indicator"><span></span><span></span><span></span></div>
        </div>
    `;
    container.appendChild(div);
    container.scrollTop = container.scrollHeight;
}

function removeTypingIndicator() {
    const el = document.getElementById('typing-msg');
    if (el) el.remove();
}

function updateCommandCount() {
    const el = document.getElementById('cmd-count');
    if (el) el.textContent = commandCount;
}

function clearChat() {
    const container = document.getElementById('chat-messages');
    if (container) {
        container.innerHTML = `
            <div class="welcome-message">
                <div class="welcome-reactor">
                    <div class="reactor-core"></div>
                    <div class="reactor-ring ring-1"></div>
                    <div class="reactor-ring ring-2"></div>
                </div>
                <h2>Welcome, Sir</h2>
                <p>I am JARVIS, your personal AI assistant. How may I help you today?</p>
                <div class="welcome-suggestions">
                    <button class="suggestion-chip" data-cmd="What can you do?">What can you do?</button>
                    <button class="suggestion-chip" data-cmd="Tell me a joke">Tell me a joke</button>
                    <button class="suggestion-chip" data-cmd="What's the weather?">Weather update</button>
                    <button class="suggestion-chip" data-cmd="Show me the news">Latest news</button>
                </div>
            </div>
        `;
        // Rebind suggestion chips
        container.querySelectorAll('.suggestion-chip').forEach(btn => {
            btn.addEventListener('click', () => {
                const input = document.getElementById('chat-input');
                if (input) input.value = btn.dataset.cmd;
                sendMessage();
            });
        });
    }
    fetch(`${API_BASE}/api/history/clear`, { method: 'POST' }).catch(() => {});
}

// ============================================================
// VOICE RECOGNITION
// ============================================================
function initVoiceRecognition() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
        console.warn('Speech Recognition not supported');
        return;
    }

    recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = true;
    recognition.lang = 'en-US';

    recognition.onstart = () => {
        isListening = true;
        const btn = document.getElementById('btn-voice');
        if (btn) btn.classList.add('listening');
        showToast('🎤 Listening...', 'info');
    };

    recognition.onresult = (event) => {
        let transcript = '';
        for (let i = event.resultIndex; i < event.results.length; i++) {
            transcript += event.results[i][0].transcript;
        }
        const input = document.getElementById('chat-input');
        if (input) input.value = transcript;

        if (event.results[event.results.length - 1].isFinal) {
            stopListening();
            // Check for wake word
            const lower = transcript.toLowerCase();
            if (lower.includes('hey jarvis') || lower.includes('jarvis')) {
                sendMessage();
            } else {
                sendMessage();
            }
        }
    };

    recognition.onerror = (event) => {
        console.warn('Speech error:', event.error);
        stopListening();
        if (event.error !== 'no-speech') {
            showToast('Voice recognition error. Try again.', 'error');
        }
    };

    recognition.onend = () => stopListening();
}

function toggleVoice() {
    if (isListening) {
        stopListening();
    } else {
        startListening();
    }
}

function startListening() {
    if (recognition) {
        try { recognition.start(); } catch {}
    } else {
        showToast('Voice recognition not available in this browser', 'error');
    }
}

function stopListening() {
    isListening = false;
    const btn = document.getElementById('btn-voice');
    if (btn) btn.classList.remove('listening');
    if (recognition) {
        try { recognition.stop(); } catch {}
    }
}

// ============================================================
// TEXT-TO-SPEECH
// ============================================================
function speak(text) {
    if (!speechSynthesis || !text) return;
    speechSynthesis.cancel();

    // Clean and limit text
    const cleanText = text.substring(0, 500)
        .replace(/https?:\/\/\S+/g, 'link')
        .replace(/[_*#]/g, '');

    const utterance = new SpeechSynthesisUtterance(cleanText);
    utterance.rate = 1.0;
    utterance.pitch = 0.9;
    utterance.volume = 0.8;

    // Try to find a good English voice
    const voices = speechSynthesis.getVoices();
    const preferred = voices.find(v => v.name.includes('Google') && v.lang.startsWith('en'))
        || voices.find(v => v.lang.startsWith('en-US'))
        || voices.find(v => v.lang.startsWith('en'));
    if (preferred) utterance.voice = preferred;

    speechSynthesis.speak(utterance);
}

// Load voices (some browsers need this)
if (speechSynthesis) {
    speechSynthesis.onvoiceschanged = () => speechSynthesis.getVoices();
}

// ============================================================
// TOAST NOTIFICATIONS
// ============================================================
function showToast(message, type = 'info') {
    const container = document.getElementById('toast-container');
    if (!container) return;

    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;
    container.appendChild(toast);

    setTimeout(() => {
        if (toast.parentNode) toast.remove();
    }, 3500);
}

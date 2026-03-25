document.addEventListener('DOMContentLoaded', () => {
    const aiToggleBtn = document.getElementById('aiToggleBtn');
    const aiChatPanel = document.getElementById('aiChatPanel');
    const closeAiBtn = document.getElementById('closeAiBtn');
    const chatForm = document.getElementById('chatForm');
    const chatInput = document.getElementById('chatInput');
    const chatHistory = document.getElementById('chatHistory');
    
    if(!aiToggleBtn || !aiChatPanel) return;

    // Toggle Chat Panel
    const togglePanel = () => {
        aiChatPanel.classList.toggle('open');
        if(aiChatPanel.classList.contains('open')) {
            setTimeout(() => chatInput.focus(), 300);
        }
    };

    aiToggleBtn.addEventListener('click', togglePanel);
    closeAiBtn.addEventListener('click', togglePanel);

    // Get CSRF Token
    const csrfToken = document.querySelector('meta[name="csrf-token"]').getAttribute('content');

    // Add Message to Chat
    const appendMessage = (text, sender) => {
        const msgDiv = document.createElement('div');
        msgDiv.className = `chat-message ${sender}`;
        msgDiv.textContent = text;
        chatHistory.appendChild(msgDiv);
        chatHistory.scrollTop = chatHistory.scrollHeight;
    };

    // Handle form submit
    chatForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const msg = chatInput.value.trim();
        if(!msg) return;

        // User message
        appendMessage(msg, 'user');
        chatInput.value = '';
        chatInput.disabled = true;

        // Temporary Loading indicator
        const loadingId = 'loading-' + Date.now();
        const loadingDiv = document.createElement('div');
        loadingDiv.id = loadingId;
        loadingDiv.className = 'chat-message bot text-gray-500';
        loadingDiv.innerHTML = '<span class="animate-pulse">Thinking...</span>';
        chatHistory.appendChild(loadingDiv);
        chatHistory.scrollTop = chatHistory.scrollHeight;

        try {
            const resp = await fetch('/api/chat/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrfToken
                },
                body: JSON.stringify({ message: msg })
            });
            const data = await resp.json();
            
            // Remove loading
            document.getElementById(loadingId).remove();

            // Bot response
            if(data.reply) {
                appendMessage(data.reply, 'bot');
            } else {
                appendMessage('Error: No response from AI.', 'bot text-red-500');
            }
        } catch (error) {
            document.getElementById(loadingId).remove();
            appendMessage('Error connecting to AI service.', 'bot text-red-500');
        } finally {
            chatInput.disabled = false;
            chatInput.focus();
        }
    });
});

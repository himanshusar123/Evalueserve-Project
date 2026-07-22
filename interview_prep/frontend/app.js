document.addEventListener('DOMContentLoaded', () => {
    // Elements
    const apiKeyInput = document.getElementById('api-key');
    const toggleKeyBtn = document.getElementById('toggle-key');
    const modelSelect = document.getElementById('model-select');
    const filesListContainer = document.getElementById('files-list');
    const welcomeBoard = document.getElementById('welcome-board');
    const messagesContainer = document.getElementById('messages-container');
    const chatForm = document.getElementById('chat-form');
    const userInput = document.getElementById('user-input');
    const clearChatBtn = document.getElementById('clear-chat');
    
    // Suggestion cards
    const suggestionCards = document.querySelectorAll('.suggestion-card');
    
    // Conversation State
    let chatHistory = [];
    
    // Configure Marked option to format clean HTML
    marked.setOptions({
        breaks: true,
        gfm: true
    });

    // 1. Initialize API Key & Model from localStorage
    const savedKey = localStorage.getItem('prep_gemini_api_key');
    if (savedKey) {
        apiKeyInput.value = savedKey;
    }
    
    const savedModel = localStorage.getItem('prep_gemini_model');
    if (savedModel) {
        modelSelect.value = savedModel;
    }
    
    // Listeners for config changes
    apiKeyInput.addEventListener('input', () => {
        localStorage.setItem('prep_gemini_api_key', apiKeyInput.value.trim());
    });
    
    modelSelect.addEventListener('change', () => {
        localStorage.setItem('prep_gemini_model', modelSelect.value);
    });
    
    toggleKeyBtn.addEventListener('click', () => {
        const isPassword = apiKeyInput.type === 'password';
        apiKeyInput.type = isPassword ? 'text' : 'password';
        toggleKeyBtn.innerHTML = isPassword ? '<i class="fa-solid fa-eye-slash"></i>' : '<i class="fa-solid fa-eye"></i>';
    });

    // 2. Load Codebase File list from API
    async function loadCodebaseList() {
        try {
            const res = await fetch('/api/codebase');
            if (!res.ok) throw new Error("Failed to load codebase status");
            const data = await res.json();
            
            filesListContainer.innerHTML = '';
            
            if (!data.files || data.files.length === 0) {
                filesListContainer.innerHTML = '<div class="file-loader"><i class="fa-solid fa-triangle-exclamation"></i> No files detected.</div>';
                return;
            }
            
            data.files.forEach(file => {
                const fileItem = document.createElement('div');
                fileItem.className = 'file-item';
                
                // Format size
                const sizeKB = (file.size / 1024).toFixed(1);
                
                // File extension icon
                let iconClass = 'fa-file-code';
                if (file.name.endsWith('.md')) iconClass = 'fa-file-lines';
                if (file.name.endsWith('.json')) iconClass = 'fa-file-invoice';
                if (file.name.endsWith('.sql')) iconClass = 'fa-database';
                
                fileItem.innerHTML = `
                    <div class="file-info">
                        <i class="fa-solid ${iconClass}"></i>
                        <div>
                            <div class="file-name" title="${file.name}">${file.name.split('/').pop()}</div>
                            <div class="file-size">${file.status === 'loaded' ? sizeKB + ' KB' : 'missing'}</div>
                        </div>
                    </div>
                    <span class="badge-loaded">${file.status === 'loaded' ? 'Active' : 'Missing'}</span>
                `;
                filesListContainer.appendChild(fileItem);
            });
            
        } catch (err) {
            console.error(err);
            filesListContainer.innerHTML = `<div class="file-loader" style="color: #ef4444;"><i class="fa-solid fa-circle-xmark"></i> Error reading files.</div>`;
        }
    }
    
    loadCodebaseList();

    // 3. Render Message Bubbles
    function appendMessage(sender, content, isError = false) {
        // Hide welcome board on first message
        if (welcomeBoard.style.display !== 'none') {
            welcomeBoard.style.display = 'none';
            messagesContainer.style.display = 'flex';
        }
        
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}`;
        
        const avatarChar = sender === 'user' ? 'U' : 'AI';
        
        let bubbleContentHtml = '';
        if (sender === 'assistant' && !isError) {
            // Render Markdown for assistant
            bubbleContentHtml = marked.parse(content);
        } else {
            // Escape HTML and render plain text for user and errors
            const tempDiv = document.createElement('div');
            tempDiv.textContent = content;
            bubbleContentHtml = isError ? `<p class="error-text">${tempDiv.innerHTML}</p>` : `<p>${tempDiv.innerHTML}</p>`;
        }
        
        messageDiv.innerHTML = `
            <div class="message-avatar">${avatarChar}</div>
            <div class="message-content-wrapper">
                <span class="message-sender">${sender === 'user' ? 'You' : 'Project Prep Coach'}</span>
                <div class="message-bubble ${isError ? 'error-bubble' : ''}">
                    ${bubbleContentHtml}
                </div>
            </div>
        `;
        
        messagesContainer.appendChild(messageDiv);
        scrollToBottom();
        return messageDiv;
    }
    
    function appendPendingBubble() {
        if (welcomeBoard.style.display !== 'none') {
            welcomeBoard.style.display = 'none';
            messagesContainer.style.display = 'flex';
        }
        
        const messageDiv = document.createElement('div');
        messageDiv.className = 'message assistant pending';
        messageDiv.innerHTML = `
            <div class="message-avatar">AI</div>
            <div class="message-content-wrapper">
                <span class="message-sender">Project Prep Coach</span>
                <div class="message-bubble">
                    <div class="dot-typing"></div>
                    <div class="dot-typing"></div>
                    <div class="dot-typing"></div>
                </div>
            </div>
        `;
        messagesContainer.appendChild(messageDiv);
        scrollToBottom();
        return messageDiv;
    }
    
    function scrollToBottom() {
        messagesContainer.parentElement.scrollTop = messagesContainer.parentElement.scrollHeight;
    }

    // 4. API Request Handler
    async function submitQuestion(questionText) {
        if (!questionText || questionText.trim() === '') return;
        
        const apiKey = apiKeyInput.value.trim();
        const model = modelSelect.value;
        
        if (!apiKey) {
            appendMessage('assistant', "⚠️ Configuration Error: Gemini API key is missing. Please enter your Gemini API Key in the sidebar to talk to the coach.", true);
            return;
        }
        
        // Render user message
        appendMessage('user', questionText);
        
        // Render pending indicator
        const pendingBubble = appendPendingBubble();
        
        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    message: questionText,
                    history: chatHistory,
                    apiKey: apiKey,
                    model: model
                })
            });
            
            // Remove typing indicator
            pendingBubble.remove();
            
            const result = await response.json();
            if (!response.ok) {
                throw new Error(result.error || "Failed to communicate with RAG engine");
            }
            
            // Render reply
            appendMessage('assistant', result.reply);
            
            // Update chat history state
            chatHistory.push({ role: 'user', content: questionText });
            chatHistory.push({ role: 'assistant', content: result.reply });
            
        } catch (err) {
            pendingBubble.remove();
            appendMessage('assistant', `❌ Error: ${err.message}`, true);
        }
    }

    // 5. Send Form Listener
    chatForm.addEventListener('submit', (e) => {
        e.preventDefault();
        const text = userInput.value.trim();
        if (text) {
            userInput.value = '';
            submitQuestion(text);
        }
    });
    
    // 6. Suggestions Cards Click listeners
    suggestionCards.forEach(card => {
        card.addEventListener('click', () => {
            const query = card.getAttribute('data-query');
            submitQuestion(query);
        });
    });
    
    // 7. Clear Chat
    clearChatBtn.addEventListener('click', () => {
        chatHistory = [];
        messagesContainer.innerHTML = '';
        messagesContainer.style.display = 'none';
        welcomeBoard.style.display = 'block';
    });
});

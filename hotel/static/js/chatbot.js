/**
 * Hotel Exotic — AI Assistant Chatbot Controller
 */

document.addEventListener('DOMContentLoaded', function() {
    const chatBubble = document.getElementById('chatbot-bubble');
    const chatWindow = document.getElementById('chatbot-window');
    const chatClose = document.getElementById('chatbot-close');
    const chatForm = document.getElementById('chatbot-form');
    const chatInput = document.getElementById('chatbot-input');
    const chatMessages = document.getElementById('chatbot-messages');

    if (!chatBubble || !chatWindow) return;

    // Toggle Chat Window
    chatBubble.addEventListener('click', () => {
        chatWindow.style.display = chatWindow.style.display === 'flex' ? 'none' : 'flex';
        // Auto scroll to bottom
        chatMessages.scrollTop = chatMessages.scrollHeight;
    });

    chatClose.addEventListener('click', () => {
        chatWindow.style.display = 'none';
    });

    // Send Message
    chatForm.addEventListener('submit', function(e) {
        e.preventDefault();
        const text = chatInput.value.trim();
        if (!text) return;

        appendMessage(text, 'user');
        chatInput.value = '';

        // Add Typing Indicator
        const typingId = showTypingIndicator();

        fetch('/api/chatbot/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken')
            },
            body: JSON.stringify({ message: text })
        })
        .then(res => res.json())
        .then(data => {
            removeTypingIndicator(typingId);
            if (data.success) {
                appendMessage(data.message, 'bot');
                if (data.suggestions && data.suggestions.length > 0) {
                    appendSuggestions(data.suggestions);
                }
            } else {
                appendMessage("Sorry, I'm having trouble connecting to the server.", 'bot');
            }
        })
        .catch(err => {
            removeTypingIndicator(typingId);
            appendMessage("Something went wrong. Please try again.", 'bot');
        });
    });

    // Message Rendering Helpers
    function appendMessage(text, sender) {
        const msgDiv = document.createElement('div');
        msgDiv.className = `chat-msg ${sender} animate__animated animate__fadeInUp`;
        
        // Simple markdown replacement for bold text in chat window
        let formattedText = text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
        formattedText = formattedText.replace(/\n/g, '<br>');
        
        msgDiv.innerHTML = formattedText;
        chatMessages.appendChild(msgDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function appendSuggestions(suggestions) {
        const sugDiv = document.createElement('div');
        sugDiv.className = 'chat-suggestions d-flex flex-wrap gap-2 my-2 animate__animated animate__fadeIn';
        suggestions.forEach(sug => {
            const btn = document.createElement('button');
            btn.className = 'btn btn-xs btn-outline-gold text-xs py-1 px-2 rounded-pill font-body';
            btn.innerText = sug;
            btn.style.fontSize = '0.75rem';
            btn.addEventListener('click', () => {
                appendMessage(sug, 'user');
                const typingId = showTypingIndicator();
                
                fetch('/api/chatbot/', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': getCookie('csrftoken')
                    },
                    body: JSON.stringify({ message: sug })
                })
                .then(res => res.json())
                .then(data => {
                    removeTypingIndicator(typingId);
                    if (data.success) {
                        appendMessage(data.message, 'bot');
                        if (data.suggestions && data.suggestions.length > 0) {
                            // Clear old suggestions if needed, or let them stack
                            appendSuggestions(data.suggestions);
                        }
                    }
                });
            });
            sugDiv.appendChild(btn);
        });
        chatMessages.appendChild(sugDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function showTypingIndicator() {
        const id = 'typing-' + Date.now();
        const typingDiv = document.createElement('div');
        typingDiv.id = id;
        typingDiv.className = 'chat-msg bot typing-msg d-flex align-items-center gap-1';
        typingDiv.innerHTML = `
            <span class="spinner-grow spinner-grow-sm text-gold" role="status"></span>
            <span class="spinner-grow spinner-grow-sm text-gold" style="animation-delay: 0.2s" role="status"></span>
            <span class="spinner-grow spinner-grow-sm text-gold" style="animation-delay: 0.4s" role="status"></span>
        `;
        chatMessages.appendChild(typingDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
        return id;
    }

    function removeTypingIndicator(id) {
        const el = document.getElementById(id);
        if (el) el.remove();
    }
});

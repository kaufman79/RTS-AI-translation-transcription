document.addEventListener('DOMContentLoaded', function() {
    const uploadForm = document.getElementById('uploadForm');
    const uploadStatus = document.getElementById('uploadStatus');
    const transcriptionSection = document.getElementById('transcriptionSection');
    const transcriptionText = document.getElementById('transcriptionText');
    const translateBtn = document.getElementById('translateBtn');
    const targetLanguage = document.getElementById('targetLanguage');
    const translationText = document.getElementById('translationText');
    const chatSection = document.getElementById('chatSection');
    const chatMessages = document.getElementById('chatMessages');
    const chatInput = document.getElementById('chatInput');
    const sendChat = document.getElementById('sendChat');

    uploadForm.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const fileInput = document.getElementById('audioFile');
        const file = fileInput.files[0];
        
        if (!file) {
            showStatus('Please select a file', 'error');
            return;
        }

        const formData = new FormData();
        formData.append('file', file);

        showStatus('Uploading and transcribing... This may take a moment.', 'loading');
        
        try {
            const response = await fetch('/upload', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (data.status === 'success') {
                showStatus('Transcription completed successfully!', 'success');
                transcriptionText.textContent = data.transcription;
                transcriptionSection.style.display = 'block';
                chatSection.style.display = 'block';
            } else {
                showStatus(data.error || 'Upload failed', 'error');
            }
        } catch (error) {
            showStatus('Error: ' + error.message, 'error');
        }
    });

    translateBtn.addEventListener('click', async function() {
        const text = transcriptionText.textContent;
        const language = targetLanguage.value;

        if (!text) {
            alert('No text to translate');
            return;
        }

        translateBtn.disabled = true;
        translateBtn.innerHTML = '<span class="spinner"></span> Translating...';

        try {
            const response = await fetch('/translate', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    text: text,
                    target_language: language
                })
            });

            const data = await response.json();

            if (data.status === 'success') {
                translationText.textContent = data.translation;
                translationText.style.display = 'block';
            } else {
                alert(data.error || 'Translation failed');
            }
        } catch (error) {
            alert('Error: ' + error.message);
        } finally {
            translateBtn.disabled = false;
            translateBtn.textContent = 'Translate';
        }
    });

    sendChat.addEventListener('click', sendChatMessage);
    chatInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            sendChatMessage();
        }
    });

    async function sendChatMessage() {
        const message = chatInput.value.trim();
        
        if (!message) return;

        addChatMessage(message, 'user');
        chatInput.value = '';

        try {
            const response = await fetch('/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    message: message
                })
            });

            const data = await response.json();

            if (data.status === 'success') {
                addChatMessage(data.reply, 'bot');
            } else {
                addChatMessage('Error: ' + (data.error || 'Chat failed'), 'bot');
            }
        } catch (error) {
            addChatMessage('Error: ' + error.message, 'bot');
        }
    }

    function addChatMessage(message, sender) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `chat-message ${sender}-message`;
        messageDiv.textContent = message;
        chatMessages.appendChild(messageDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function showStatus(message, type) {
        uploadStatus.textContent = message;
        uploadStatus.className = `status-${type}`;
        uploadStatus.style.display = 'block';
    }
});
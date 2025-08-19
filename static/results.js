document.addEventListener('DOMContentLoaded', function() {
    const progressSection = document.getElementById('progressSection');
    const errorSection = document.getElementById('errorSection');
    const resultsSection = document.getElementById('resultsSection');
    const chatSection = document.getElementById('chatSection');
    
    const progressFill = document.getElementById('progressFill');
    const progressText = document.getElementById('progressText');
    const errorMessage = document.getElementById('errorMessage');
    const transcriptionText = document.getElementById('transcriptionText');
    const translationText = document.getElementById('translationText');
    
    let isProcessingComplete = false;
    let pollInterval;

    // Initialize page based on current status
    initializePage();

    // Set up event listeners
    setupEventListeners();

    function initializePage() {
        if (initialError) {
            showError(initialError);
            return;
        }

        if (initialStatus === 'completed' && initialTranscription && initialTranslation) {
            showResults(initialTranscription, initialTranslation);
            isProcessingComplete = true;
        } else {
            startPolling();
        }
    }

    function startPolling() {
        pollInterval = setInterval(checkStatus, 2000); // Poll every 2 seconds
        checkStatus(); // Initial check
    }

    function stopPolling() {
        if (pollInterval) {
            clearInterval(pollInterval);
            pollInterval = null;
        }
    }

    async function checkStatus() {
        try {
            const response = await fetch(`/status/${taskId}`);
            const data = await response.json();

            if (response.ok) {
                updateProgress(data);
                
                if (data.status === 'completed') {
                    stopPolling();
                    showResults(data.transcription, data.translation);
                    isProcessingComplete = true;
                } else if (data.status === 'error') {
                    stopPolling();
                    showError(data.error);
                }
            } else {
                console.error('Status check failed:', data.error);
            }
        } catch (error) {
            console.error('Status check error:', error);
        }
    }

    function updateProgress(data) {
        const status = data.status;
        const progress = data.progress || 0;

        // Update progress bar
        progressFill.style.width = `${progress}%`;

        // Update progress text
        const statusMessages = {
            'uploaded': 'File uploaded successfully',
            'extracting_audio': 'Extracting audio from video...',
            'transcribing': 'Transcribing audio to text...',
            'translating': 'Translating to Spanish...',
            'completed': 'Processing completed!'
        };
        
        progressText.textContent = statusMessages[status] || 'Processing...';

        // Update step indicators
        updateStepIndicators(status);
    }

    function updateStepIndicators(currentStatus) {
        const steps = ['uploaded', 'extracting_audio', 'transcribing', 'translating', 'completed'];
        const statusMap = {
            'uploaded': 0,
            'extracting_audio': 1,
            'transcribing': 2,
            'translating': 3,
            'completed': 4
        };

        const currentStepIndex = statusMap[currentStatus] || 0;

        steps.forEach((step, index) => {
            const stepElement = document.getElementById(`step-${step.replace('_', '-')}`);
            if (stepElement) {
                stepElement.classList.remove('active', 'completed');
                if (index < currentStepIndex) {
                    stepElement.classList.add('completed');
                } else if (index === currentStepIndex) {
                    stepElement.classList.add('active');
                }
            }
        });
    }

    function showResults(transcription, translation) {
        progressSection.style.display = 'none';
        errorSection.style.display = 'none';
        resultsSection.style.display = 'block';
        chatSection.style.display = 'block';

        transcriptionText.textContent = transcription;
        translationText.textContent = translation;
    }

    function showError(error) {
        progressSection.style.display = 'none';
        resultsSection.style.display = 'none';
        chatSection.style.display = 'none';
        errorSection.style.display = 'block';
        errorMessage.textContent = error;
    }

    function setupEventListeners() {
        // Copy buttons
        document.getElementById('copyTranscription')?.addEventListener('click', () => {
            copyToClipboard(transcriptionText.textContent, 'English transcription copied!');
        });

        document.getElementById('copyTranslation')?.addEventListener('click', () => {
            copyToClipboard(translationText.textContent, 'Spanish translation copied!');
        });

        // Download button
        document.getElementById('downloadResults')?.addEventListener('click', downloadResults);

        // Edit buttons
        document.getElementById('editTranscription')?.addEventListener('click', () => {
            toggleEdit(transcriptionText, 'editTranscription');
        });

        document.getElementById('editTranslation')?.addEventListener('click', () => {
            toggleEdit(translationText, 'editTranslation');
        });

        // Re-translate button
        document.getElementById('retranslate')?.addEventListener('click', retranslate);

        // Chat functionality
        const chatInput = document.getElementById('chatInput');
        const sendChatBtn = document.getElementById('sendChat');

        sendChatBtn?.addEventListener('click', sendChatMessage);
        chatInput?.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                sendChatMessage();
            }
        });
    }

    function copyToClipboard(text, successMessage) {
        navigator.clipboard.writeText(text).then(() => {
            showToast(successMessage);
        }).catch(() => {
            // Fallback for older browsers
            const textArea = document.createElement('textarea');
            textArea.value = text;
            document.body.appendChild(textArea);
            textArea.select();
            document.execCommand('copy');
            document.body.removeChild(textArea);
            showToast(successMessage);
        });
    }

    function downloadResults() {
        const content = `RTS Lecture Translation Results
========================

English Transcription:
${transcriptionText.textContent}

Spanish Translation:
${translationText.textContent}

Generated on: ${new Date().toLocaleString()}
`;

        const blob = new Blob([content], { type: 'text/plain' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'lecture_translation.txt';
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
        
        showToast('Results downloaded successfully!');
    }

    function toggleEdit(element, buttonId) {
        const button = document.getElementById(buttonId);
        const isEditing = element.contentEditable === 'true';

        if (isEditing) {
            element.contentEditable = 'false';
            button.textContent = 'Edit';
            button.classList.remove('btn-primary');
            button.classList.add('btn-secondary');
        } else {
            element.contentEditable = 'true';
            element.focus();
            button.textContent = 'Save';
            button.classList.remove('btn-secondary');
            button.classList.add('btn-primary');
        }
    }

    async function retranslate() {
        const button = document.getElementById('retranslate');
        const originalText = button.textContent;
        
        button.disabled = true;
        button.innerHTML = '<span class="spinner"></span> Translating...';

        try {
            const response = await fetch('/translate', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    text: transcriptionText.textContent,
                    target_language: 'Spanish'
                })
            });

            const data = await response.json();

            if (data.status === 'success') {
                translationText.textContent = data.translation;
                showToast('Translation updated successfully!');
            } else {
                showToast('Translation failed: ' + (data.error || 'Unknown error'), 'error');
            }
        } catch (error) {
            showToast('Translation failed: ' + error.message, 'error');
        } finally {
            button.disabled = false;
            button.textContent = originalText;
        }
    }

    async function sendChatMessage() {
        const chatInput = document.getElementById('chatInput');
        const chatMessages = document.getElementById('chatMessages');
        const sendBtn = document.getElementById('sendChat');
        
        const message = chatInput.value.trim();
        if (!message) return;

        // Add user message
        addChatMessage(message, 'user');
        chatInput.value = '';

        // Disable send button
        sendBtn.disabled = true;
        sendBtn.innerHTML = '<span class="spinner"></span>';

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
        } finally {
            sendBtn.disabled = false;
            sendBtn.textContent = 'Send';
        }
    }

    function addChatMessage(message, sender) {
        const chatMessages = document.getElementById('chatMessages');
        const messageDiv = document.createElement('div');
        messageDiv.className = `chat-message ${sender}-message`;
        messageDiv.textContent = message;
        chatMessages.appendChild(messageDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function showToast(message, type = 'success') {
        // Create toast element
        const toast = document.createElement('div');
        toast.className = `toast toast-${type}`;
        toast.textContent = message;
        toast.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: ${type === 'error' ? '#e74c3c' : '#27ae60'};
            color: white;
            padding: 1rem 1.5rem;
            border-radius: 8px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.2);
            z-index: 1000;
            opacity: 0;
            transform: translateX(100%);
            transition: all 0.3s ease;
        `;

        document.body.appendChild(toast);

        // Animate in
        setTimeout(() => {
            toast.style.opacity = '1';
            toast.style.transform = 'translateX(0)';
        }, 100);

        // Remove after 3 seconds
        setTimeout(() => {
            toast.style.opacity = '0';
            toast.style.transform = 'translateX(100%)';
            setTimeout(() => {
                if (toast.parentNode) {
                    toast.parentNode.removeChild(toast);
                }
            }, 300);
        }, 3000);
    }

    // Cleanup on page unload
    window.addEventListener('beforeunload', () => {
        stopPolling();
    });
});
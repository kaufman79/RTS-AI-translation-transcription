document.addEventListener('DOMContentLoaded', function() {
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('audioFile');
    const selectFileBtn = document.getElementById('selectFile');
    const uploadBtn = document.getElementById('uploadBtn');
    const fileInfo = document.getElementById('fileInfo');
    const uploadStatus = document.getElementById('uploadStatus');

    let selectedFile = null;

    // File selection handlers
    selectFileBtn.addEventListener('click', () => fileInput.click());
    uploadArea.addEventListener('click', () => fileInput.click());

    fileInput.addEventListener('change', handleFileSelection);

    // Drag and drop handlers
    uploadArea.addEventListener('dragover', handleDragOver);
    uploadArea.addEventListener('dragleave', handleDragLeave);
    uploadArea.addEventListener('drop', handleDrop);

    // Upload handler
    uploadBtn.addEventListener('click', handleUpload);

    function handleFileSelection(event) {
        const file = event.target.files[0];
        if (file) {
            setSelectedFile(file);
        }
    }

    function handleDragOver(event) {
        event.preventDefault();
        uploadArea.classList.add('dragover');
    }

    function handleDragLeave(event) {
        event.preventDefault();
        uploadArea.classList.remove('dragover');
    }

    function handleDrop(event) {
        event.preventDefault();
        uploadArea.classList.remove('dragover');
        
        const files = event.dataTransfer.files;
        if (files.length > 0) {
            const file = files[0];
            setSelectedFile(file);
            // Update the file input
            const dt = new DataTransfer();
            dt.items.add(file);
            fileInput.files = dt.files;
        }
    }

    function setSelectedFile(file) {
        selectedFile = file;
        
        // Validate file type
        const allowedTypes = ['audio/wav', 'audio/mp3', 'audio/mpeg', 'audio/mp4', 'audio/m4a', 'audio/flac', 
                             'video/mp4', 'video/avi', 'video/mov', 'video/wmv', 'video/mkv', 'video/webm'];
        const allowedExtensions = ['wav', 'mp3', 'mp4', 'm4a', 'flac', 'avi', 'mov', 'wmv', 'mkv', 'webm'];
        
        const fileExtension = file.name.split('.').pop().toLowerCase();
        const isValidType = allowedTypes.includes(file.type) || allowedExtensions.includes(fileExtension);
        
        if (!isValidType) {
            showStatus('Invalid file type. Please select an audio or video file.', 'error');
            selectedFile = null;
            uploadBtn.disabled = true;
            fileInfo.style.display = 'none';
            return;
        }

        // Check file size (500MB limit)
        const maxSize = 500 * 1024 * 1024; // 500MB
        if (file.size > maxSize) {
            showStatus('File too large. Maximum size is 500MB.', 'error');
            selectedFile = null;
            uploadBtn.disabled = true;
            fileInfo.style.display = 'none';
            return;
        }

        // Show file info
        displayFileInfo(file);
        uploadBtn.disabled = false;
        hideStatus();
    }

    function displayFileInfo(file) {
        const fileSize = formatFileSize(file.size);
        const fileType = getFileType(file);
        
        fileInfo.innerHTML = `
            <div style="display: flex; align-items: center; gap: 1rem;">
                <div style="font-size: 2rem;">${getFileIcon(file)}</div>
                <div>
                    <div style="font-weight: 500; color: #2c3e50;">${file.name}</div>
                    <div style="color: #7f8c8d; font-size: 0.9rem;">${fileSize} • ${fileType}</div>
                </div>
            </div>
        `;
        fileInfo.style.display = 'block';
    }

    function formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }

    function getFileType(file) {
        const extension = file.name.split('.').pop().toLowerCase();
        const videoFormats = ['mp4', 'avi', 'mov', 'wmv', 'mkv', 'webm'];
        return videoFormats.includes(extension) ? 'Video File' : 'Audio File';
    }

    function getFileIcon(file) {
        const extension = file.name.split('.').pop().toLowerCase();
        const videoFormats = ['mp4', 'avi', 'mov', 'wmv', 'mkv', 'webm'];
        return videoFormats.includes(extension) ? '🎬' : '🎵';
    }

    async function handleUpload() {
        if (!selectedFile) {
            showStatus('Please select a file first.', 'error');
            return;
        }

        const formData = new FormData();
        formData.append('file', selectedFile);

        // Disable upload button and show loading state
        uploadBtn.disabled = true;
        uploadBtn.innerHTML = '<span class="spinner"></span> Uploading...';
        showStatus('Uploading file and starting processing...', 'info');

        try {
            const response = await fetch('/upload', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (response.ok && data.status === 'processing_started') {
                showStatus('Upload successful! Redirecting to results page...', 'success');
                
                // Redirect to results page
                setTimeout(() => {
                    window.location.href = data.redirect_url;
                }, 1000);
            } else {
                throw new Error(data.error || 'Upload failed');
            }
        } catch (error) {
            console.error('Upload error:', error);
            showStatus(`Upload failed: ${error.message}`, 'error');
        } finally {
            // Reset upload button
            uploadBtn.disabled = false;
            uploadBtn.innerHTML = 'Upload & Process';
        }
    }

    function showStatus(message, type) {
        uploadStatus.textContent = message;
        uploadStatus.className = `status-message status-${type}`;
        uploadStatus.style.display = 'block';
    }

    function hideStatus() {
        uploadStatus.style.display = 'none';
    }
});
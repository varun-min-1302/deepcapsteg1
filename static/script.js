// Hybrid Caption Stega - Frontend JavaScript

// Global variables
let originalImageFile = null;

// DOM elements
const captionForm = document.getElementById('caption-form');
const embedForm = document.getElementById('embed-form');
const decodeForm = document.getElementById('decode-form');

const captionImage = document.getElementById('caption-image');
const embedImage = document.getElementById('embed-image');
const decodeImage = document.getElementById('decode-image');

const captionTextarea = document.getElementById('caption-textarea');
const captionToUse = document.getElementById('caption-to-use');
const secretMessage = document.getElementById('secret-message');

// Image preview functionality
function createImagePreview(file, previewContainer) {
    if (file && file.type.startsWith('image/')) {
        const reader = new FileReader();
        reader.onload = function(e) {
            previewContainer.innerHTML = `<img src="${e.target.result}" alt="Preview">`;
        };
        reader.readAsDataURL(file);
    } else {
        previewContainer.innerHTML = '';
    }
}

// Event listeners for image previews
captionImage.addEventListener('change', function() {
    createImagePreview(this.files[0], document.getElementById('caption-preview'));
    // Store the original image file for later use
    originalImageFile = this.files[0];
});

embedImage.addEventListener('change', function() {
    createImagePreview(this.files[0], document.getElementById('embed-preview'));
});

decodeImage.addEventListener('change', function() {
    createImagePreview(this.files[0], document.getElementById('decode-preview'));
});

// Utility functions
function showLoading(section) {
    const loading = document.getElementById(`${section}-loading`);
    const result = document.getElementById(`${section}-result`);
    const button = document.querySelector(`#${section}-form button[type="submit"]`);
    
    if (loading) loading.style.display = 'block';
    if (result) result.style.display = 'none';
    if (button) button.disabled = true;
}

function hideLoading(section) {
    const loading = document.getElementById(`${section}-loading`);
    const button = document.querySelector(`#${section}-form button[type="submit"]`);
    
    if (loading) loading.style.display = 'none';
    if (button) button.disabled = false;
}

function showResult(section, message, type = 'info') {
    const result = document.getElementById(`${section}-result`);
    if (result) {
        result.className = `result ${type}`;
        result.innerHTML = message;
        result.style.display = 'block';
    }
}

function showStatus(message, type = 'info') {
    // Remove existing status messages
    const existingStatus = document.querySelector('.status-message');
    if (existingStatus) {
        existingStatus.remove();
    }
    
    // Create new status message
    const statusDiv = document.createElement('div');
    statusDiv.className = `status-message ${type}`;
    statusDiv.textContent = message;
    
    // Insert at the top of main
    const main = document.querySelector('main');
    if (main) {
        main.insertBefore(statusDiv, main.firstChild);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (statusDiv.parentNode) {
                statusDiv.remove();
            }
        }, 5000);
    }
}

// Section 1: Generate Caption
captionForm.addEventListener('submit', async function(e) {
    e.preventDefault();
    
    if (!captionImage.files[0]) {
        showStatus('Please select an image first', 'error');
        return;
    }
    
    showLoading('caption');
    showStatus('Generating caption...', 'info');
    
    const formData = new FormData();
    formData.append('image', captionImage.files[0]);
    
    try {
        const response = await fetch('/generate_caption', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        hideLoading('caption');
        
        if (data.success) {
            // Display caption in textarea
            captionTextarea.value = data.caption;
            showResult('caption', `
                <label for="caption-textarea">Generated Caption:</label>
                <textarea id="caption-textarea" placeholder="Caption will appear here...">${data.caption}</textarea>
                <button type="button" id="use-caption-btn">Use Caption</button>
            `, 'success');
            
            // Re-attach event listener for the new button
            const useCaptionBtn = document.getElementById('use-caption-btn');
            if (useCaptionBtn) {
                useCaptionBtn.addEventListener('click', useCaption);
            }
            
            showStatus('Caption generated successfully!', 'success');
        } else {
            showResult('caption', `<strong>Error:</strong> ${data.error}`, 'error');
            showStatus('Failed to generate caption', 'error');
        }
    } catch (error) {
        hideLoading('caption');
        showResult('caption', `<strong>Error:</strong> ${error.message}`, 'error');
        showStatus('Network error occurred', 'error');
    }
});

// Use Caption functionality
function useCaption() {
    const caption = captionTextarea.value.trim();
    if (caption) {
        captionToUse.value = caption;
        showStatus('Caption copied to Embed section!', 'success');
    } else {
        showStatus('Please enter a caption first', 'error');
    }
}

// Section 2: Embed & Download
embedForm.addEventListener('submit', async function(e) {
    e.preventDefault();
    
    // Use original image from Section 1 if no new image uploaded
    const imageFile = embedImage.files[0] || originalImageFile;
    
    if (!imageFile) {
        showStatus('Please select an image first', 'error');
        return;
    }
    
    if (!secretMessage.value.trim()) {
        showStatus('Please enter a secret message', 'error');
        return;
    }
    
    if (!captionToUse.value.trim()) {
        showStatus('Please use a caption from Section 1 first', 'error');
        return;
    }
    
    showLoading('embed');
    showStatus('Embedding message...', 'info');
    
    const formData = new FormData();
    formData.append('image', imageFile);
    formData.append('secret', secretMessage.value);
    formData.append('caption', captionToUse.value);
    
    try {
        const response = await fetch('/encode', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        hideLoading('embed');
        
        if (data.success) {
            const downloadLink = `<a href="${data.download_url}" class="download-link" download>Download Encoded Image</a>`;
            showResult('embed', `
                <strong>Success!</strong> ${data.message}<br>
                ${downloadLink}
            `, 'success');
            showStatus('Message embedded successfully!', 'success');
        } else {
            showResult('embed', `<strong>Error:</strong> ${data.error}`, 'error');
            showStatus('Failed to embed message', 'error');
        }
    } catch (error) {
        hideLoading('embed');
        showResult('embed', `<strong>Error:</strong> ${error.message}`, 'error');
        showStatus('Network error occurred', 'error');
    }
});

// Section 3: Decode Image
decodeForm.addEventListener('submit', async function(e) {
    e.preventDefault();
    
    if (!decodeImage.files[0]) {
        showStatus('Please select an image first', 'error');
        return;
    }
    
    showLoading('decode');
    showStatus('Decoding message...', 'info');
    
    const formData = new FormData();
    formData.append('image', decodeImage.files[0]);
    
    try {
        const response = await fetch('/decode', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        hideLoading('decode');
        
        if (data.success) {
            if (data.secret) {
                showResult('decode', `
                    <strong>Extracted Secret Message:</strong><br>
                    <div style="background: #f7fafc; padding: 1rem; border-radius: 6px; margin-top: 0.5rem; font-family: monospace; word-break: break-all;">
                        "${data.secret}"
                    </div>
                `, 'success');
                showStatus('Secret message extracted successfully!', 'success');
            } else {
                showResult('decode', `
                    <strong>No Hidden Message Found</strong><br>
                    ${data.message}
                `, 'info');
                showStatus('No hidden message found in image', 'info');
            }
        } else {
            showResult('decode', `<strong>Error:</strong> ${data.error}`, 'error');
            showStatus('Failed to decode message', 'error');
        }
    } catch (error) {
        hideLoading('decode');
        showResult('decode', `<strong>Error:</strong> ${error.message}`, 'error');
        showStatus('Network error occurred', 'error');
    }
});

// Initialize the app
document.addEventListener('DOMContentLoaded', function() {
    showStatus('Welcome to Hybrid Caption Stega! Upload an image to get started.', 'info');
});

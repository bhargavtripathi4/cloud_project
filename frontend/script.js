// Configuration
const API_BASE_URL = 'http://localhost:5000/api';
let currentUser = null;
let currentFileId = null;
let authToken = localStorage.getItem('authToken');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    setupEventListeners();
    if (authToken) {
        showDashboard();
    } else {
        showAuthSection();
    }
});

// ==================== EVENT LISTENERS ====================

function setupEventListeners() {
    // Auth form
    document.getElementById('authForm').addEventListener('submit', handleAuthSubmit);
    document.getElementById('toggleBtn').addEventListener('click', toggleAuthMode);
    document.getElementById('logoutBtn').addEventListener('click', logout);

    // File operations
    document.getElementById('uploadBtn').addEventListener('click', uploadFile);
    document.getElementById('fileInput').addEventListener('change', handleFileSelect);

    // Modal
    document.querySelector('.close').addEventListener('click', closeModal);
    document.getElementById('fileModal').addEventListener('click', closeModalOnBackdrop);

    // Modal actions
    document.getElementById('downloadBtn').addEventListener('click', downloadFile);
    document.getElementById('deleteBtn').addEventListener('click', deleteFile);
    document.getElementById('versionsBtn').addEventListener('click', showVersions);
    document.getElementById('newVersionBtn').addEventListener('click', showNewVersionForm);
    document.getElementById('confirmVersionBtn').addEventListener('click', uploadNewVersion);
}

// ==================== AUTHENTICATION ====================

async function handleAuthSubmit(e) {
    e.preventDefault();
    const isRegister = document.getElementById('registerFields').style.display !== 'none';
    
    const messageDiv = document.getElementById('authMessage');
    messageDiv.innerHTML = '';

    try {
        let requestData;
        if (isRegister) {
            requestData = {
                username: document.getElementById('regUsername').value,
                email: document.getElementById('regEmail').value,
                password: document.getElementById('password').value
            };
        } else {
            requestData = {
                username: document.getElementById('loginUsername').value,
                password: document.getElementById('password').value
            };
        }

        const endpoint = isRegister ? '/auth/register' : '/auth/login';
        const response = await fetch(`${API_BASE_URL}${endpoint}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(requestData)
        });

        const data = await response.json();

        if (!response.ok) {
            showMessage(messageDiv, data.message, 'error');
            return;
        }

        if (isRegister) {
            showMessage(messageDiv, 'Registration successful! Please login.', 'success');
            setTimeout(() => toggleAuthMode(), 2000);
        } else {
            authToken = data.token;
            currentUser = data.user;
            localStorage.setItem('authToken', authToken);
            localStorage.setItem('user', JSON.stringify(currentUser));
            showMessage(messageDiv, 'Login successful!', 'success');
            setTimeout(showDashboard, 1000);
        }
    } catch (error) {
        showMessage(messageDiv, 'An error occurred: ' + error.message, 'error');
    }
}

function toggleAuthMode() {
    const isRegister = document.getElementById('registerFields').style.display !== 'none';
    
    if (isRegister) {
        // Switch to login
        document.getElementById('registerFields').style.display = 'none';
        document.getElementById('loginFields').style.display = 'block';
        document.getElementById('authTitle').textContent = 'Login';
        document.getElementById('submitBtn').textContent = 'Login';
        document.getElementById('toggleText').textContent = "Don't have an account?";
        document.getElementById('toggleBtn').textContent = 'Register here';
    } else {
        // Switch to register
        document.getElementById('registerFields').style.display = 'block';
        document.getElementById('loginFields').style.display = 'none';
        document.getElementById('authTitle').textContent = 'Register';
        document.getElementById('submitBtn').textContent = 'Register';
        document.getElementById('toggleText').textContent = 'Already have an account?';
        document.getElementById('toggleBtn').textContent = 'Login here';
    }
    
    document.getElementById('authMessage').innerHTML = '';
}

function logout() {
    localStorage.removeItem('authToken');
    localStorage.removeItem('user');
    authToken = null;
    currentUser = null;
    showAuthSection();
    resetAuthForm();
}

// ==================== UI SECTIONS ====================

function showAuthSection() {
    document.getElementById('authSection').style.display = 'block';
    document.getElementById('dashboardSection').style.display = 'none';
    document.getElementById('navMenu').style.display = 'none';
}

function showDashboard() {
    const user = JSON.parse(localStorage.getItem('user'));
    if (user) {
        currentUser = user;
        document.getElementById('userName').textContent = `Welcome, ${user.username}`;
    }
    
    document.getElementById('authSection').style.display = 'none';
    document.getElementById('dashboardSection').style.display = 'block';
    document.getElementById('navMenu').style.display = 'flex';
    
    loadFiles();
}

function resetAuthForm() {
    document.getElementById('authForm').reset();
    document.getElementById('registerFields').style.display = 'none';
    document.getElementById('loginFields').style.display = 'block';
    document.getElementById('authTitle').textContent = 'Login';
    document.getElementById('submitBtn').textContent = 'Login';
}

// ==================== FILE OPERATIONS ====================

function handleFileSelect(e) {
    const file = e.target.files[0];
    if (file) {
        const sizeMB = (file.size / 1024 / 1024).toFixed(2);
        if (sizeMB > 100) {
            showMessage(document.getElementById('uploadMessage'), 'File size must be less than 100MB', 'error');
            e.target.value = '';
        }
    }
}

async function uploadFile() {
    const fileInput = document.getElementById('fileInput');
    const file = fileInput.files[0];
    const messageDiv = document.getElementById('uploadMessage');
    
    if (!file) {
        showMessage(messageDiv, 'Please select a file', 'warning');
        return;
    }

    const formData = new FormData();
    formData.append('file', file);

    try {
        const response = await fetch(`${API_BASE_URL}/files/upload`, {
            method: 'POST',
            headers: { 'Authorization': `Bearer ${authToken}` },
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            showMessage(messageDiv, data.message, 'error');
            return;
        }

        showMessage(messageDiv, 'File uploaded successfully!', 'success');
        fileInput.value = '';
        loadFiles();
    } catch (error) {
        showMessage(messageDiv, 'Upload failed: ' + error.message, 'error');
    }
}

async function loadFiles() {
    const container = document.getElementById('filesContainer');
    
    try {
        const response = await fetch(`${API_BASE_URL}/files/list`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });

        const data = await response.json();

        if (!response.ok || !data.files) {
            container.innerHTML = '<p class="loading">No files uploaded yet</p>';
            return;
        }

        if (data.files.length === 0) {
            container.innerHTML = '<p class="loading">No files uploaded yet. Upload your first file above!</p>';
            return;
        }

        container.innerHTML = data.files.map(file => `
            <div class="file-item" onclick="openFileModal(${file.id}, '${file.filename}')">
                <div class="file-icon">${getFileIcon(file.filename)}</div>
                <div class="file-info">
                    <div class="file-name">${file.filename}</div>
                    <div class="file-details">
                        <span>Size: ${formatFileSize(file.size)}</span>
                        <span>Version: ${file.version}</span>
                        <span>Uploaded: ${new Date(file.uploaded_at).toLocaleDateString()}</span>
                        ${file.is_backed_up ? '<span class="badge backup">Backed Up</span>' : ''}
                        ${file.is_replicated ? '<span class="badge">Replicated</span>' : ''}
                    </div>
                </div>
            </div>
        `).join('');
    } catch (error) {
        container.innerHTML = `<p class="loading" style="color: red;">Error loading files: ${error.message}</p>`;
    }
}

// ==================== FILE MODAL ====================

function openFileModal(fileId, fileName) {
    currentFileId = fileId;
    document.getElementById('modalTitle').textContent = fileName;
    document.getElementById('fileDetailsContent').innerHTML = `
        <p><strong>File Name:</strong> ${fileName}</p>
        <p><strong>File ID:</strong> ${fileId}</p>
    `;
    document.getElementById('versionList').style.display = 'none';
    document.getElementById('newVersionForm').style.display = 'none';
    document.getElementById('modalMessage').innerHTML = '';
    document.getElementById('fileModal').style.display = 'flex';
}

function closeModal() {
    document.getElementById('fileModal').style.display = 'none';
    currentFileId = null;
}

function closeModalOnBackdrop(e) {
    if (e.target === document.getElementById('fileModal')) {
        closeModal();
    }
}

async function downloadFile() {
    if (!currentFileId) return;

    try {
        const response = await fetch(`${API_BASE_URL}/files/${currentFileId}/download`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });

        if (!response.ok) {
            showMessage(document.getElementById('modalMessage'), 'Failed to download file', 'error');
            return;
        }

        const blob = await response.blob();
        const fileName = document.getElementById('modalTitle').textContent;
        const url = window.URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = fileName;
        document.body.appendChild(link);
        link.click();
        link.remove();
    } catch (error) {
        showMessage(document.getElementById('modalMessage'), 'Download error: ' + error.message, 'error');
    }
}

async function deleteFile() {
    if (!currentFileId) return;

    if (!confirm('Are you sure you want to delete this file? It cannot be recovered.')) {
        return;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/files/${currentFileId}/delete`, {
            method: 'DELETE',
            headers: { 'Authorization': `Bearer ${authToken}` }
        });

        const data = await response.json();

        if (!response.ok) {
            showMessage(document.getElementById('modalMessage'), data.message, 'error');
            return;
        }

        showMessage(document.getElementById('modalMessage'), 'File deleted successfully!', 'success');
        setTimeout(() => {
            closeModal();
            loadFiles();
        }, 1500);
    } catch (error) {
        showMessage(document.getElementById('modalMessage'), 'Delete failed: ' + error.message, 'error');
    }
}

// ==================== VERSIONING ====================

async function showVersions() {
    if (!currentFileId) return;

    try {
        const response = await fetch(`${API_BASE_URL}/files/${currentFileId}/versions`, {
            headers: { 'Authorization': `Bearer ${authToken}` }
        });

        const data = await response.json();

        if (!response.ok) {
            showMessage(document.getElementById('modalMessage'), 'Failed to load versions', 'error');
            return;
        }

        const versionList = document.getElementById('versionList');
        const versionsContainer = document.getElementById('versionsContainer');

        versionsContainer.innerHTML = data.versions.map((version, index) => `
            <div class="version-item" onclick="restoreVersion(${version.version})">
                <strong>Version ${version.version}</strong> ${version.version === data.current_version ? '<span class="badge" style="background-color: var(--success-color);">Current</span>' : ''}
                <br><small>${version.uploaded_at || 'N/A'}</small>
            </div>
        `).join('');

        versionList.style.display = 'block';
        document.getElementById('newVersionForm').style.display = 'none';
    } catch (error) {
        showMessage(document.getElementById('modalMessage'), 'Error loading versions: ' + error.message, 'error');
    }
}

async function restoreVersion(version) {
    if (!currentFileId) return;

    if (!confirm(`Restore to version ${version}?`)) {
        return;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/files/${currentFileId}/restore/${version}`, {
            method: 'POST',
            headers: { 'Authorization': `Bearer ${authToken}` }
        });

        const data = await response.json();

        if (!response.ok) {
            showMessage(document.getElementById('modalMessage'), data.message, 'error');
            return;
        }

        showMessage(document.getElementById('modalMessage'), `Version ${version} restored! Current version: ${data.current_version}`, 'success');
        setTimeout(() => {
            closeModal();
            loadFiles();
        }, 2000);
    } catch (error) {
        showMessage(document.getElementById('modalMessage'), 'Restore failed: ' + error.message, 'error');
    }
}

function showNewVersionForm() {
    document.getElementById('newVersionForm').style.display = 'block';
    document.getElementById('versionList').style.display = 'none';
}

async function uploadNewVersion() {
    if (!currentFileId) return;

    const fileInput = document.getElementById('newVersionInput');
    const file = fileInput.files[0];
    const messageDiv = document.getElementById('modalMessage');

    if (!file) {
        showMessage(messageDiv, 'Please select a file', 'warning');
        return;
    }

    const formData = new FormData();
    formData.append('file', file);

    try {
        const response = await fetch(`${API_BASE_URL}/files/${currentFileId}/upload-version`, {
            method: 'POST',
            headers: { 'Authorization': `Bearer ${authToken}` },
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            showMessage(messageDiv, data.message, 'error');
            return;
        }

        showMessage(messageDiv, `New version uploaded! Version: ${data.new_version}`, 'success');
        fileInput.value = '';
        setTimeout(() => {
            closeModal();
            loadFiles();
        }, 1500);
    } catch (error) {
        showMessage(messageDiv, 'Version upload failed: ' + error.message, 'error');
    }
}

// ==================== UTILITY FUNCTIONS ====================

function getFileIcon(fileName) {
    const ext = fileName.split('.').pop().toLowerCase();
    const icons = {
        pdf: '📄',
        doc: '📝',
        docx: '📝',
        xls: '📊',
        xlsx: '📊',
        txt: '📃',
        jpg: '🖼️',
        jpeg: '🖼️',
        png: '🖼️',
        gif: '🖼️',
        zip: '🗜️',
        rar: '🗜️',
        mp4: '🎥',
        mp3: '🎵',
        default: '📦'
    };
    return icons[ext] || icons.default;
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

function showMessage(element, message, type = 'info') {
    element.innerHTML = message;
    element.className = `message show ${type}`;
    
    if (type !== 'error') {
        setTimeout(() => {
            element.classList.remove('show');
        }, 5000);
    }
}

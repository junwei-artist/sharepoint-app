// SharePoint File Browser - Main JavaScript

const API_BASE = '/api';

let currentPath = '';
let viewMode = 'thumbnail';
let readOnlyMode = false;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    checkReadOnlyMode();
    // Set initial view mode (this will also call loadFiles())
    setViewMode('thumbnail');
    
    // Event listeners
    document.getElementById('refreshBtn').addEventListener('click', loadFiles);
    document.getElementById('uploadBtn').addEventListener('click', () => {
        if (!readOnlyMode) {
            document.getElementById('fileInput').click();
        }
    });
    document.getElementById('newFolderBtn').addEventListener('click', showNewFolderDialog);
    document.getElementById('fileInput').addEventListener('change', handleFileUpload);
    document.getElementById('listViewBtn').addEventListener('click', () => setViewMode('list'));
    document.getElementById('thumbnailViewBtn').addEventListener('click', () => setViewMode('thumbnail'));
});

// Check if server is in read-only mode
async function checkReadOnlyMode() {
    try {
        const response = await fetch(`${API_BASE}/health`);
        const data = await response.json();
        readOnlyMode = data.read_only || false;
        updateUIForReadOnly();
    } catch (err) {
        console.error('Failed to check read-only mode:', err);
    }
}

// Update UI based on read-only mode
function updateUIForReadOnly() {
    const uploadBtn = document.getElementById('uploadBtn');
    const newFolderBtn = document.getElementById('newFolderBtn');
    
    if (readOnlyMode) {
        uploadBtn.disabled = true;
        uploadBtn.style.opacity = '0.5';
        uploadBtn.title = 'Read-only mode: Upload disabled';
        
        newFolderBtn.disabled = true;
        newFolderBtn.style.opacity = '0.5';
        newFolderBtn.title = 'Read-only mode: Create folder disabled';
        
        // Add read-only indicator
        const header = document.querySelector('header h1');
        if (header && !header.textContent.includes('(Read-Only)')) {
            header.textContent += ' (Read-Only)';
        }
    } else {
        uploadBtn.disabled = false;
        uploadBtn.style.opacity = '1';
        uploadBtn.title = '';
        
        newFolderBtn.disabled = false;
        newFolderBtn.style.opacity = '1';
        newFolderBtn.title = '';
    }
}

// Load files from current path
async function loadFiles() {
    const loading = document.getElementById('loading');
    const error = document.getElementById('error');
    const fileList = document.getElementById('fileList');
    const thumbnailGrid = document.getElementById('thumbnailGrid');
    
    loading.style.display = 'block';
    error.style.display = 'none';
    fileList.innerHTML = '';
    thumbnailGrid.innerHTML = '';
    
    try {
        const url = `${API_BASE}/files${currentPath ? '?path=' + encodeURIComponent(currentPath) : ''}`;
        const response = await fetch(url);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        updateBreadcrumbs(data.current_path);
        renderFiles(data.items);
        
    } catch (err) {
        error.textContent = `Error loading files: ${err.message}`;
        error.style.display = 'block';
    } finally {
        loading.style.display = 'none';
    }
}

// Update breadcrumbs
function updateBreadcrumbs(path) {
    const breadcrumbs = document.getElementById('breadcrumbs');
    const parts = path ? path.split('/').filter(p => p) : [];
    
    let html = '<a href="/" class="breadcrumb" data-path="">Home</a>';
    
    let current = '';
    parts.forEach(part => {
        current += (current ? '/' : '') + part;
        html += `<a href="#" class="breadcrumb" data-path="${current}">${part}</a>`;
    });
    
    breadcrumbs.innerHTML = html;
    
    // Add click handlers
    breadcrumbs.querySelectorAll('.breadcrumb').forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const path = link.getAttribute('data-path') || '';
            navigateToPath(path);
        });
    });
}

// Navigate to path
function navigateToPath(path) {
    currentPath = path;
    loadFiles();
}

// Render files
function renderFiles(items) {
    if (viewMode === 'list') {
        renderListView(items);
    } else {
        renderThumbnailView(items);
    }
}

// Render list view
function renderListView(items) {
    const fileList = document.getElementById('fileList');
    const thumbnailGrid = document.getElementById('thumbnailGrid');
    
    fileList.style.display = 'block';
    thumbnailGrid.style.display = 'none';
    
    if (items.length === 0) {
        fileList.innerHTML = '<div class="file-item"><div class="file-info">No files or folders</div></div>';
        return;
    }
    
    fileList.innerHTML = items.map(item => {
        const icon = item.is_dir ? '📁' : getFileIcon(item.name, item.mime_type);
        const size = item.is_dir ? '' : formatSize(item.size);
        const modified = formatDate(item.modified);
        
        return `
            <div class="file-item" data-name="${escapeHtml(item.name)}" data-is-dir="${item.is_dir}">
                <div class="file-icon">${icon}</div>
                <div class="file-info">
                    <div class="file-name">${escapeHtml(item.name)}</div>
                    <div class="file-meta">${size} • ${modified}</div>
                </div>
                <div class="file-actions">
                    ${!item.is_dir ? `<button class="btn btn-secondary" onclick="downloadFile('${escapeHtml(item.name)}')">⬇️ Download</button>` : ''}
                    ${!readOnlyMode ? `<button class="btn btn-danger" onclick="deleteItem('${escapeHtml(item.name)}', ${item.is_dir})">🗑️ Delete</button>` : ''}
                </div>
            </div>
        `;
    }).join('');
    
    // Add click handlers for files and folders
    fileList.querySelectorAll('.file-item').forEach(item => {
        item.addEventListener('click', (e) => {
            // Don't trigger if clicking on a button or inside file-actions
            if (e.target.tagName === 'BUTTON' || e.target.closest('.file-actions')) {
                return;
            }
            
            const name = item.getAttribute('data-name');
            const isDir = item.getAttribute('data-is-dir') === 'True' || item.getAttribute('data-is-dir') === 'true';
            
            if (isDir) {
                // Navigate to folder
                navigateToPath(currentPath ? `${currentPath}/${name}` : name);
            } else {
                // Download file
                downloadFile(name);
            }
        });
    });
}

// Render thumbnail view
function renderThumbnailView(items) {
    const fileList = document.getElementById('fileList');
    const thumbnailGrid = document.getElementById('thumbnailGrid');
    
    fileList.style.display = 'none';
    thumbnailGrid.style.display = 'grid';
    
    if (items.length === 0) {
        thumbnailGrid.innerHTML = '<div style="grid-column: 1/-1; text-align: center; padding: 40px;">No files or folders</div>';
        return;
    }
    
    thumbnailGrid.innerHTML = items.map(item => {
        if (item.is_dir) {
            return `
                <div class="thumbnail-item" data-name="${escapeHtml(item.name)}" data-is-dir="true">
                    <div class="thumbnail-content">
                        <div class="folder-icon">📁</div>
                        <div class="thumbnail-name">${escapeHtml(item.name)}</div>
                    </div>
                    <div class="thumbnail-actions">
                        ${!readOnlyMode ? `<button class="btn btn-danger btn-small" onclick="deleteItem('${escapeHtml(item.name)}', true); event.stopPropagation();">🗑️</button>` : ''}
                    </div>
                </div>
            `;
        } else {
            const isImage = item.mime_type && item.mime_type.startsWith('image/');
            const thumbnailUrl = isImage 
                ? `${API_BASE}/files/thumbnail?path=${encodeURIComponent(currentPath)}&filename=${encodeURIComponent(item.name)}`
                : null;
            
            return `
                <div class="thumbnail-item" data-name="${escapeHtml(item.name)}" data-is-dir="false">
                    <div class="thumbnail-content">
                        ${thumbnailUrl 
                            ? `<img src="${thumbnailUrl}" alt="${escapeHtml(item.name)}" class="thumbnail-img" onerror="this.style.display='none'; this.nextElementSibling.style.display='block';">`
                            : ''
                        }
                        <div class="folder-icon" style="display: ${thumbnailUrl ? 'none' : 'block'}">📄</div>
                        <div class="thumbnail-name">${escapeHtml(item.name)}</div>
                    </div>
                    <div class="thumbnail-actions">
                        <button class="btn btn-secondary btn-small" onclick="downloadFile('${escapeHtml(item.name)}'); event.stopPropagation();">⬇️</button>
                        ${!readOnlyMode ? `<button class="btn btn-danger btn-small" onclick="deleteItem('${escapeHtml(item.name)}', false); event.stopPropagation();">🗑️</button>` : ''}
                    </div>
                </div>
            `;
        }
    }).join('');
    
    // Add click handlers
    thumbnailGrid.querySelectorAll('.thumbnail-item').forEach(item => {
        item.addEventListener('click', (e) => {
            // Don't trigger if clicking on a button or inside thumbnail-actions
            if (e.target.tagName === 'BUTTON' || e.target.closest('.thumbnail-actions')) {
                return;
            }
            
            const name = item.getAttribute('data-name');
            const isDir = item.getAttribute('data-is-dir') === 'true';
            if (isDir) {
                navigateToPath(currentPath ? `${currentPath}/${name}` : name);
            } else {
                downloadFile(name);
            }
        });
    });
}

// Set view mode
function setViewMode(mode) {
    viewMode = mode;
    document.getElementById('listViewBtn').classList.toggle('active', mode === 'list');
    document.getElementById('thumbnailViewBtn').classList.toggle('active', mode === 'thumbnail');
    loadFiles();
}

// Download file
async function downloadFile(filename) {
    const url = `${API_BASE}/files/download?path=${encodeURIComponent(currentPath)}&filename=${encodeURIComponent(filename)}`;
    window.open(url, '_blank');
}

// Delete item
async function deleteItem(name, isDir) {
    if (readOnlyMode) {
        alert('Read-only mode: Cannot delete files or folders');
        return;
    }
    
    if (!confirm(`Are you sure you want to delete ${isDir ? 'folder' : 'file'} "${name}"?`)) {
        return;
    }
    
    try {
        const url = `${API_BASE}/files/delete?path=${encodeURIComponent(currentPath)}&name=${encodeURIComponent(name)}`;
        const response = await fetch(url, { method: 'DELETE' });
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({ detail: `HTTP error! status: ${response.status}` }));
            throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
        }
        
        loadFiles();
    } catch (err) {
        alert(`Error deleting item: ${err.message}`);
    }
}

// WebSocket connection for upload progress
let uploadWebSocket = null;
let currentUploadId = null;

// Handle file upload
async function handleFileUpload(event) {
    if (readOnlyMode) {
        alert('Read-only mode: Cannot upload files');
        document.getElementById('fileInput').value = '';
        return;
    }
    
    const files = event.target.files;
    if (files.length === 0) return;
    
    // Upload files one by one with progress tracking
    for (const file of files) {
        await uploadFileWithProgress(file);
    }
    
    document.getElementById('fileInput').value = '';
    loadFiles();
}

// Upload file with WebSocket progress tracking
async function uploadFileWithProgress(file) {
    // Generate unique upload ID
    const uploadId = `upload_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
    currentUploadId = uploadId;
    
    // Connect WebSocket for progress updates
    const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${wsProtocol}//${window.location.host}/ws/upload/${uploadId}`;
    
    try {
        uploadWebSocket = new WebSocket(wsUrl);
        
        uploadWebSocket.onmessage = (event) => {
            const data = JSON.parse(event.data);
            handleUploadProgress(data, file);
        };
        
        uploadWebSocket.onerror = (error) => {
            console.error('WebSocket error:', error);
            // Fallback to regular upload without progress
            uploadFileWithoutProgress(file);
        };
        
        uploadWebSocket.onopen = () => {
            // Start upload when WebSocket is ready
            uploadFileToServer(file, uploadId);
        };
        
    } catch (err) {
        console.error('Failed to connect WebSocket:', err);
        // Fallback to regular upload
        uploadFileWithoutProgress(file);
    }
}

// Upload file to server
async function uploadFileToServer(file, uploadId) {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('path', currentPath);
    formData.append('upload_id', uploadId);
    
    try {
        const response = await fetch(`${API_BASE}/files/upload`, {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({ detail: `HTTP error! status: ${response.status}` }));
            throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
        }
        
        // Close WebSocket after successful upload
        if (uploadWebSocket) {
            uploadWebSocket.close();
            uploadWebSocket = null;
        }
        
    } catch (err) {
        if (uploadWebSocket) {
            uploadWebSocket.close();
            uploadWebSocket = null;
        }
        alert(`Error uploading ${file.name}: ${err.message}`);
        closeUploadProgress();
    }
}

// Fallback upload without progress
async function uploadFileWithoutProgress(file) {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('path', currentPath);
    
    try {
        const response = await fetch(`${API_BASE}/files/upload`, {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({ detail: `HTTP error! status: ${response.status}` }));
            throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
        }
    } catch (err) {
        alert(`Error uploading ${file.name}: ${err.message}`);
    }
}

// Handle upload progress updates
function handleUploadProgress(data, file) {
    const container = document.getElementById('uploadProgressContainer');
    const progressBar = document.getElementById('uploadProgressBar');
    const progressText = document.getElementById('uploadProgressText');
    const progressSpeed = document.getElementById('uploadProgressSpeed');
    const progressSize = document.getElementById('uploadProgressSize');
    const filename = document.getElementById('uploadProgressFilename');
    
    if (data.type === 'start') {
        container.style.display = 'block';
        filename.textContent = file.name;
        progressBar.style.width = '0%';
        progressText.textContent = '0%';
        progressSpeed.textContent = '0 KB/s';
        progressSize.textContent = '0 / 0 MB';
    } else if (data.type === 'progress') {
        const percent = Math.min(Math.round(data.progress), 100);
        const speed = formatSpeed(data.speed);
        const uploaded = formatSize(data.bytes_uploaded);
        const total = formatSize(data.total_size || data.bytes_uploaded);
        
        progressBar.style.width = `${percent}%`;
        progressText.textContent = `${percent}%`;
        progressSpeed.textContent = speed;
        progressSize.textContent = `${uploaded} / ${total}`;
    } else if (data.type === 'complete') {
        progressBar.style.width = '100%';
        progressText.textContent = '100%';
        const avgSpeed = formatSpeed(data.average_speed);
        progressSpeed.textContent = `Complete - ${avgSpeed} avg`;
        progressSize.textContent = formatSize(data.size);
        
        // Auto-close after 2 seconds
        setTimeout(() => {
            closeUploadProgress();
        }, 2000);
        
        if (uploadWebSocket) {
            uploadWebSocket.close();
            uploadWebSocket = null;
        }
    } else if (data.type === 'error') {
        alert(`Upload error: ${data.error}`);
        closeUploadProgress();
        if (uploadWebSocket) {
            uploadWebSocket.close();
            uploadWebSocket = null;
        }
    }
}

// Close upload progress bar
function closeUploadProgress() {
    const container = document.getElementById('uploadProgressContainer');
    container.style.display = 'none';
    
    if (uploadWebSocket) {
        uploadWebSocket.close();
        uploadWebSocket = null;
    }
    currentUploadId = null;
}

// Format speed
function formatSpeed(bytesPerSecond) {
    if (bytesPerSecond < 1024) {
        return `${Math.round(bytesPerSecond)} B/s`;
    } else if (bytesPerSecond < 1024 * 1024) {
        return `${(bytesPerSecond / 1024).toFixed(1)} KB/s`;
    } else {
        return `${(bytesPerSecond / (1024 * 1024)).toFixed(2)} MB/s`;
    }
}

// Show new folder dialog
function showNewFolderDialog() {
    if (readOnlyMode) {
        alert('Read-only mode: Cannot create folders');
        return;
    }
    const name = prompt('Enter folder name:');
    if (!name) return;
    
    createFolder(name);
}

// Create folder
async function createFolder(name) {
    if (readOnlyMode) {
        alert('Read-only mode: Cannot create folders');
        return;
    }
    
    try {
        const url = `${API_BASE}/files/mkdir?path=${encodeURIComponent(currentPath)}&dirname=${encodeURIComponent(name)}`;
        const response = await fetch(url, { method: 'POST' });
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({ detail: `HTTP error! status: ${response.status}` }));
            throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
        }
        
        loadFiles();
    } catch (err) {
        alert(`Error creating folder: ${err.message}`);
    }
}

// Utility functions
function formatSize(bytes) {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString() + ' ' + date.toLocaleTimeString();
}

function getFileIcon(filename, mimeType) {
    const ext = filename.split('.').pop().toLowerCase();
    const icons = {
        'jpg': '🖼️', 'jpeg': '🖼️', 'png': '🖼️', 'gif': '🖼️', 'webp': '🖼️',
        'pdf': '📄', 'doc': '📄', 'docx': '📄',
        'mp4': '🎥', 'avi': '🎥', 'mov': '🎥',
        'mp3': '🎵', 'wav': '🎵',
        'zip': '📦', 'rar': '📦', '7z': '📦'
    };
    return icons[ext] || '📄';
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}


/* ═══════════════════════════════════════════════
   MULTITUBE — Frontend Application Logic
   ═══════════════════════════════════════════════ */

// ── State ──
let channels = [];
let selectedFile = null;

// ── DOM Elements ──
const channelCountEl = document.getElementById('channel-count');
const countNumberEl = document.querySelector('.count-number');
const channelsGrid = document.getElementById('channels-grid');
const emptyChannels = document.getElementById('empty-channels');
const addChannelBtn = document.getElementById('add-channel-btn');

const uploadSection = document.getElementById('upload-section');
const uploadForm = document.getElementById('upload-form');
const dropZone = document.getElementById('drop-zone');
const videoFileInput = document.getElementById('video-file');
const dropZoneContent = document.getElementById('drop-zone-content');
const fileSelectedEl = document.getElementById('file-selected');
const fileNameEl = document.getElementById('file-name');
const fileSizeEl = document.getElementById('file-size');
const removeFileBtn = document.getElementById('remove-file');
const uploadBtn = document.getElementById('upload-btn');

const videoTitle = document.getElementById('video-title');
const videoDescription = document.getElementById('video-description');
const titleCount = document.getElementById('title-count');
const descCount = document.getElementById('desc-count');

const channelSelectSection = document.getElementById('channel-select-section');
const channelCheckboxes = document.getElementById('channel-checkboxes');

const progressSection = document.getElementById('progress-section');
const progressSubtitle = document.getElementById('progress-subtitle');
const progressCards = document.getElementById('progress-cards');
const uploadResults = document.getElementById('upload-results');
const newUploadBtn = document.getElementById('new-upload-btn');

// ── Initialize ──
document.addEventListener('DOMContentLoaded', () => {
  loadChannels();
  setupEventListeners();
  checkUrlParams();
});

// ── Event Listeners ──
function setupEventListeners() {
  // Add channel
  addChannelBtn.addEventListener('click', () => {
    window.location.href = '/auth/google';
  });

  // Drop zone — click to browse
  dropZone.addEventListener('click', (e) => {
    if (e.target.closest('#remove-file')) return;
    videoFileInput.click();
  });

  // File input change
  videoFileInput.addEventListener('change', (e) => {
    if (e.target.files.length > 0) {
      handleFileSelect(e.target.files[0]);
    }
  });

  // Drag & Drop
  dropZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZone.classList.add('drag-over');
  });

  dropZone.addEventListener('dragleave', () => {
    dropZone.classList.remove('drag-over');
  });

  dropZone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.classList.remove('drag-over');
    if (e.dataTransfer.files.length > 0) {
      handleFileSelect(e.dataTransfer.files[0]);
    }
  });

  // Remove file
  removeFileBtn.addEventListener('click', (e) => {
    e.stopPropagation();
    clearFile();
  });

  // Character counters
  videoTitle.addEventListener('input', () => {
    titleCount.textContent = videoTitle.value.length;
    updateUploadButton();
  });

  videoDescription.addEventListener('input', () => {
    descCount.textContent = videoDescription.value.length;
  });

  // Form submit
  uploadForm.addEventListener('submit', handleUpload);

  // New upload
  newUploadBtn.addEventListener('click', resetUpload);
}

// ── URL Params (success/error messages after OAuth) ──
function checkUrlParams() {
  const params = new URLSearchParams(window.location.search);

  if (params.get('success')) {
    showToast(params.get('success'), 'success');
    window.history.replaceState({}, '', '/');
  }

  if (params.get('error')) {
    showToast(params.get('error'), 'error');
    window.history.replaceState({}, '', '/');
  }
}

// ── Load Channels ──
async function loadChannels() {
  try {
    const res = await fetch('/auth/channels');
    const data = await res.json();
    channels = data.channels || [];
    renderChannels();
    renderChannelCheckboxes();
    updateUploadButton();
  } catch (error) {
    console.error('Failed to load channels:', error);
    showToast('Failed to load channels', 'error');
  }
}

// ── Render Channels ──
function renderChannels() {
  // Update count
  countNumberEl.textContent = channels.length;

  if (channels.length === 0) {
    channelsGrid.style.display = 'none';
    emptyChannels.style.display = 'block';
    return;
  }

  emptyChannels.style.display = 'none';
  channelsGrid.style.display = 'grid';

  channelsGrid.innerHTML = channels
    .map(
      (channel) => `
    <div class="channel-card" data-channel-id="${channel.channelId}">
      <div class="channel-card-header">
        ${
          channel.thumbnail
            ? `<img class="channel-avatar" src="${channel.thumbnail}" alt="${channel.title}" />`
            : `<div class="channel-avatar-placeholder">${channel.title.charAt(0).toUpperCase()}</div>`
        }
        <div class="channel-info">
          <h3>${escapeHtml(channel.title)}</h3>
          <p>${channel.channelId}</p>
        </div>
      </div>
      <div class="channel-stats">
        <div class="stat">
          <span class="stat-value">${formatNumber(channel.subscriberCount)}</span>
          <span class="stat-label">Subscribers</span>
        </div>
        <div class="stat">
          <span class="stat-value">${formatNumber(channel.videoCount)}</span>
          <span class="stat-label">Videos</span>
        </div>
      </div>
      <div class="channel-card-actions">
        <button class="btn-danger-sm" onclick="removeChannel('${channel.channelId}')">
          Remove
        </button>
      </div>
    </div>
  `
    )
    .join('');
}

// ── Render Channel Checkboxes ──
function renderChannelCheckboxes() {
  if (channels.length <= 1) {
    channelSelectSection.style.display = 'none';
    return;
  }

  channelSelectSection.style.display = 'block';

  channelCheckboxes.innerHTML = channels
    .map(
      (channel) => `
    <label class="channel-checkbox selected">
      <input type="checkbox" value="${channel.channelId}" checked />
      <div class="cb-avatar">${channel.title.charAt(0).toUpperCase()}</div>
      <span class="cb-name">${escapeHtml(channel.title)}</span>
    </label>
  `
    )
    .join('');

  // Toggle selected class
  channelCheckboxes.querySelectorAll('.channel-checkbox').forEach((label) => {
    const checkbox = label.querySelector('input');
    checkbox.addEventListener('change', () => {
      label.classList.toggle('selected', checkbox.checked);
      updateUploadButton();
    });
  });
}

// ── Remove Channel ──
async function removeChannel(channelId) {
  if (!confirm('Are you sure you want to remove this channel?')) return;

  try {
    const res = await fetch(`/auth/channels/${channelId}`, { method: 'DELETE' });
    const data = await res.json();

    if (res.ok) {
      showToast(data.message, 'success');
      loadChannels();
    } else {
      showToast(data.error || 'Failed to remove channel', 'error');
    }
  } catch (error) {
    showToast('Failed to remove channel', 'error');
  }
}

// ── File Handling ──
function handleFileSelect(file) {
  // Check if it's a video file
  if (!file.type.startsWith('video/')) {
    showToast('Please select a video file', 'error');
    return;
  }

  selectedFile = file;
  dropZoneContent.style.display = 'none';
  fileSelectedEl.style.display = 'flex';
  fileNameEl.textContent = file.name;
  fileSizeEl.textContent = formatFileSize(file.size);
  dropZone.style.borderStyle = 'solid';
  dropZone.style.borderColor = 'rgba(34, 197, 94, 0.3)';
  updateUploadButton();
}

function clearFile() {
  selectedFile = null;
  videoFileInput.value = '';
  dropZoneContent.style.display = 'block';
  fileSelectedEl.style.display = 'none';
  dropZone.style.borderStyle = 'dashed';
  dropZone.style.borderColor = '';
  updateUploadButton();
}

// ── Update Upload Button State ──
function updateUploadButton() {
  const hasFile = selectedFile !== null;
  const hasTitle = videoTitle.value.trim().length > 0;
  const hasChannels = channels.length > 0;

  let selectedCount = channels.length;
  if (channels.length > 1) {
    const checked = channelCheckboxes.querySelectorAll('input:checked');
    selectedCount = checked.length;
  }

  uploadBtn.disabled = !hasFile || !hasTitle || !hasChannels || selectedCount === 0;

  // Update button text
  const btnText = uploadBtn.querySelector('span');
  if (selectedCount > 0) {
    btnText.textContent = `Upload to ${selectedCount} Channel${selectedCount > 1 ? 's' : ''}`;
  } else {
    btnText.textContent = 'Select at least one channel';
  }
}

// ── Handle Upload ──
async function handleUpload(e) {
  e.preventDefault();

  if (!selectedFile) {
    showToast('Please select a video file', 'error');
    return;
  }

  // Get selected channels
  let selectedChannelIds;
  if (channels.length <= 1) {
    selectedChannelIds = channels.map((c) => c.channelId);
  } else {
    const checked = channelCheckboxes.querySelectorAll('input:checked');
    selectedChannelIds = Array.from(checked).map((cb) => cb.value);
  }

  if (selectedChannelIds.length === 0) {
    showToast('Please select at least one channel', 'error');
    return;
  }

  // Build form data
  const formData = new FormData();
  formData.append('video', selectedFile);
  formData.append('title', videoTitle.value.trim());
  formData.append('description', videoDescription.value.trim());
  formData.append('tags', document.getElementById('video-tags').value.trim());
  formData.append('categoryId', document.getElementById('video-category').value);
  formData.append('privacy', document.getElementById('video-privacy').value);
  formData.append('channels', JSON.stringify(selectedChannelIds));

  // Disable form
  uploadBtn.disabled = true;
  uploadBtn.innerHTML = '<span class="spinner"></span> <span>Uploading...</span>';

  try {
    const res = await fetch('/upload', {
      method: 'POST',
      body: formData,
    });

    const data = await res.json();

    if (!res.ok) {
      throw new Error(data.error || 'Upload failed');
    }

    // Show progress section
    showProgressSection(data);

    // Connect to SSE for progress updates
    connectProgressSSE(data.sessionId);
  } catch (error) {
    showToast(error.message || 'Upload failed', 'error');
    uploadBtn.disabled = false;
    uploadBtn.innerHTML = `
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
        <polyline points="17 8 12 3 7 8" />
        <line x1="12" y1="3" x2="12" y2="15" />
      </svg>
      <span>Upload to All Channels</span>
    `;
    updateUploadButton();
  }
}

// ── Show Progress Section ──
function showProgressSection(data) {
  uploadSection.style.display = 'none';
  progressSection.style.display = 'block';
  uploadResults.style.display = 'none';

  progressCards.innerHTML = data.channels
    .map(
      (ch) => `
    <div class="progress-card" id="progress-${ch.channelId}">
      <div class="progress-card-header">
        <div class="progress-card-left">
          <div class="progress-avatar">${ch.channelTitle.charAt(0).toUpperCase()}</div>
          <span class="progress-channel-name">${escapeHtml(ch.channelTitle)}</span>
        </div>
        <span class="progress-status status-pending" id="status-${ch.channelId}">Pending</span>
      </div>
      <div class="progress-bar-container">
        <div class="progress-bar" id="bar-${ch.channelId}" style="width: 0%"></div>
      </div>
      <div class="progress-details">
        <span class="progress-percentage" id="percent-${ch.channelId}">0%</span>
        <span id="bytes-${ch.channelId}">Waiting...</span>
      </div>
      <div id="extra-${ch.channelId}"></div>
    </div>
  `
    )
    .join('');
}

// ── Connect to SSE for Progress Updates ──
function connectProgressSSE(sessionId) {
  const eventSource = new EventSource(`/upload/progress/${sessionId}`);

  eventSource.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data);
      updateProgress(data);

      if (data.isDone) {
        eventSource.close();
        onUploadComplete(data);
      }
    } catch (err) {
      console.error('SSE parse error:', err);
    }
  };

  eventSource.onerror = () => {
    console.error('SSE connection error');
    eventSource.close();
  };
}

// ── Update Progress UI ──
function updateProgress(data) {
  data.channels.forEach((ch) => {
    const statusEl = document.getElementById(`status-${ch.channelId}`);
    const barEl = document.getElementById(`bar-${ch.channelId}`);
    const percentEl = document.getElementById(`percent-${ch.channelId}`);
    const bytesEl = document.getElementById(`bytes-${ch.channelId}`);
    const extraEl = document.getElementById(`extra-${ch.channelId}`);

    if (!statusEl) return;

    // Update status badge
    statusEl.className = `progress-status status-${ch.status}`;
    statusEl.textContent =
      ch.status === 'uploading'
        ? 'Uploading'
        : ch.status === 'completed'
        ? 'Completed'
        : ch.status === 'failed'
        ? 'Failed'
        : 'Pending';

    // Update progress bar
    barEl.style.width = `${ch.progress}%`;
    barEl.className = `progress-bar ${ch.status === 'completed' ? 'completed' : ch.status === 'failed' ? 'failed' : ''}`;

    // Update percentage
    percentEl.textContent = `${ch.progress}%`;

    // Update bytes
    if (ch.status === 'uploading' && ch.bytesRead) {
      bytesEl.textContent = `${formatFileSize(ch.bytesRead)} / ${formatFileSize(ch.totalBytes)}`;
    } else if (ch.status === 'completed') {
      bytesEl.textContent = 'Upload complete!';
    } else if (ch.status === 'failed') {
      bytesEl.textContent = 'Upload failed';
    }

    // Show link on completion
    if (ch.status === 'completed' && ch.result && !extraEl.innerHTML) {
      extraEl.innerHTML = `
        <a class="progress-link" href="${ch.result.url}" target="_blank" rel="noopener">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6" />
            <polyline points="15 3 21 3 21 9" />
            <line x1="10" y1="14" x2="21" y2="3" />
          </svg>
          Watch on YouTube
        </a>
      `;
    }

    // Show error
    if (ch.status === 'failed' && ch.error && !extraEl.innerHTML) {
      extraEl.innerHTML = `<div class="progress-error">${escapeHtml(ch.error)}</div>`;
    }
  });
}

// ── Upload Complete ──
function onUploadComplete(data) {
  const completed = data.channels.filter((c) => c.status === 'completed').length;
  const failed = data.channels.filter((c) => c.status === 'failed').length;
  const total = data.channels.length;

  progressSubtitle.textContent = `Done! ${completed}/${total} uploads successful${failed > 0 ? `, ${failed} failed` : ''}`;
  uploadResults.style.display = 'block';

  if (completed === total) {
    showToast(`🎉 Video uploaded to all ${total} channels!`, 'success');
  } else if (completed > 0) {
    showToast(`Video uploaded to ${completed}/${total} channels. ${failed} failed.`, 'info');
  } else {
    showToast('All uploads failed. Please check your connections.', 'error');
  }
}

// ── Reset Upload Form ──
function resetUpload() {
  progressSection.style.display = 'none';
  uploadSection.style.display = 'block';

  clearFile();
  videoTitle.value = '';
  videoDescription.value = '';
  document.getElementById('video-tags').value = '';
  titleCount.textContent = '0';
  descCount.textContent = '0';

  uploadBtn.innerHTML = `
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
      <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
      <polyline points="17 8 12 3 7 8" />
      <line x1="12" y1="3" x2="12" y2="15" />
    </svg>
    <span>Upload to All Channels</span>
  `;
  updateUploadButton();
  loadChannels();
}

// ── Utility Functions ──
function escapeHtml(str) {
  const div = document.createElement('div');
  div.textContent = str;
  return div.innerHTML;
}

function formatNumber(num) {
  const n = parseInt(num) || 0;
  if (n >= 1000000) return (n / 1000000).toFixed(1) + 'M';
  if (n >= 1000) return (n / 1000).toFixed(1) + 'K';
  return n.toString();
}

function formatFileSize(bytes) {
  if (!bytes) return '0 B';
  const units = ['B', 'KB', 'MB', 'GB'];
  let i = 0;
  let size = bytes;
  while (size >= 1024 && i < units.length - 1) {
    size /= 1024;
    i++;
  }
  return `${size.toFixed(i > 0 ? 1 : 0)} ${units[i]}`;
}

function showToast(message, type = 'info') {
  const container = document.getElementById('toast-container');

  const toast = document.createElement('div');
  toast.className = `toast toast-${type}`;
  toast.textContent = message;

  container.appendChild(toast);

  // Auto remove after 5 seconds
  setTimeout(() => {
    toast.classList.add('toast-exit');
    setTimeout(() => toast.remove(), 300);
  }, 5000);
}

// Make removeChannel available globally
window.removeChannel = removeChannel;

const express = require('express');
const router = express.Router();
const fs = require('fs');
const path = require('path');
const upload = require('../middleware/multer');
const youtubeService = require('../services/youtube');
const tokenStore = require('../services/tokenStore');

// Store for active upload sessions (SSE clients)
const uploadSessions = new Map();

// Upload video to all connected channels
router.post('/', upload.single('video'), async (req, res) => {
  if (!req.file) {
    return res.status(400).json({ error: 'No video file uploaded' });
  }

  const channels = tokenStore.getChannels();
  if (channels.length === 0) {
    // Clean up uploaded file
    fs.unlinkSync(req.file.path);
    return res.status(400).json({ error: 'No channels connected. Please connect at least one YouTube channel.' });
  }

  const metadata = {
    title: req.body.title || 'Untitled Video',
    description: req.body.description || '',
    tags: req.body.tags || '',
    categoryId: req.body.categoryId || '22',
    privacy: req.body.privacy || 'private',
  };

  // Get selected channels (or all if none specified)
  let selectedChannelIds;
  try {
    selectedChannelIds = req.body.channels ? JSON.parse(req.body.channels) : channels.map((c) => c.channelId);
  } catch {
    selectedChannelIds = channels.map((c) => c.channelId);
  }

  const selectedChannels = channels.filter((c) => selectedChannelIds.includes(c.channelId));

  if (selectedChannels.length === 0) {
    fs.unlinkSync(req.file.path);
    return res.status(400).json({ error: 'No valid channels selected' });
  }

  // Create upload session
  const sessionId = Date.now().toString(36) + Math.random().toString(36).slice(2);
  const session = {
    id: sessionId,
    videoPath: req.file.path,
    metadata,
    channels: selectedChannels.map((c) => ({
      channelId: c.channelId,
      channelTitle: c.title,
      status: 'pending',
      progress: 0,
      result: null,
      error: null,
    })),
    startedAt: new Date().toISOString(),
    clients: [],
  };

  uploadSessions.set(sessionId, session);

  // Send session ID immediately
  res.json({
    sessionId,
    message: `Upload started to ${selectedChannels.length} channel(s)`,
    channels: session.channels,
  });

  // Start uploading to all channels (in sequence to avoid overwhelming)
  processUploads(session, selectedChannels);
});

// Process uploads sequentially
async function processUploads(session, selectedChannels) {
  for (let i = 0; i < selectedChannels.length; i++) {
    const channelData = selectedChannels[i];
    const channelStatus = session.channels[i];

    channelStatus.status = 'uploading';
    broadcastProgress(session);

    try {
      const result = await youtubeService.uploadVideo(
        channelData,
        session.videoPath,
        session.metadata,
        (progress, bytesRead, totalBytes) => {
          channelStatus.progress = progress;
          channelStatus.bytesRead = bytesRead;
          channelStatus.totalBytes = totalBytes;
          broadcastProgress(session);
        }
      );

      channelStatus.status = 'completed';
      channelStatus.progress = 100;
      channelStatus.result = result;
      console.log(`✅ Upload complete: "${session.metadata.title}" → ${channelData.title} (${result.url})`);
    } catch (error) {
      channelStatus.status = 'failed';
      channelStatus.error = error.message || 'Upload failed';
      console.error(`❌ Upload failed: "${session.metadata.title}" → ${channelData.title}:`, error.message);
    }

    broadcastProgress(session);
  }

  // Clean up video file after all uploads complete
  try {
    if (fs.existsSync(session.videoPath)) {
      fs.unlinkSync(session.videoPath);
      console.log('🗑️ Temp video file cleaned up');
    }
  } catch (err) {
    console.error('Failed to clean up temp file:', err);
  }

  // Send final status
  broadcastProgress(session, true);

  // Clean up session after 5 minutes
  setTimeout(() => {
    uploadSessions.delete(session.id);
  }, 5 * 60 * 1000);
}

// Broadcast progress to all SSE clients for this session
function broadcastProgress(session, isDone = false) {
  const data = {
    sessionId: session.id,
    channels: session.channels,
    isDone,
  };

  const message = `data: ${JSON.stringify(data)}\n\n`;

  session.clients.forEach((client) => {
    try {
      client.write(message);
      if (isDone) {
        client.end();
      }
    } catch {
      // Client disconnected
    }
  });
}

// SSE endpoint for upload progress
router.get('/progress/:sessionId', (req, res) => {
  const session = uploadSessions.get(req.params.sessionId);

  if (!session) {
    return res.status(404).json({ error: 'Upload session not found' });
  }

  // Set up SSE
  res.writeHead(200, {
    'Content-Type': 'text/event-stream',
    'Cache-Control': 'no-cache',
    Connection: 'keep-alive',
    'Access-Control-Allow-Origin': '*',
  });

  // Send current state immediately
  const currentState = {
    sessionId: session.id,
    channels: session.channels,
    isDone: session.channels.every((c) => c.status === 'completed' || c.status === 'failed'),
  };
  res.write(`data: ${JSON.stringify(currentState)}\n\n`);

  // Register this client
  session.clients.push(res);

  // Remove client on disconnect
  req.on('close', () => {
    session.clients = session.clients.filter((c) => c !== res);
  });
});

// Get upload session status
router.get('/status/:sessionId', (req, res) => {
  const session = uploadSessions.get(req.params.sessionId);

  if (!session) {
    return res.status(404).json({ error: 'Upload session not found' });
  }

  res.json({
    sessionId: session.id,
    channels: session.channels,
    startedAt: session.startedAt,
    isDone: session.channels.every((c) => c.status === 'completed' || c.status === 'failed'),
  });
});

module.exports = router;

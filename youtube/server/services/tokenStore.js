const fs = require('fs');
const path = require('path');

const TOKENS_DIR = path.join(__dirname, '../../tokens');
const TOKENS_FILE = path.join(TOKENS_DIR, 'channels.json');

// Ensure tokens directory and file exist
function ensureStore() {
  if (!fs.existsSync(TOKENS_DIR)) {
    fs.mkdirSync(TOKENS_DIR, { recursive: true });
  }
  if (!fs.existsSync(TOKENS_FILE)) {
    fs.writeFileSync(TOKENS_FILE, JSON.stringify([], null, 2));
  }
}

// Get all stored channels
function getChannels() {
  ensureStore();
  try {
    const data = fs.readFileSync(TOKENS_FILE, 'utf-8');
    return JSON.parse(data);
  } catch {
    return [];
  }
}

// Save a channel with its tokens
function saveChannel(channelData) {
  const channels = getChannels();

  // Check if channel already exists (update tokens)
  const existingIndex = channels.findIndex((c) => c.channelId === channelData.channelId);

  if (existingIndex >= 0) {
    channels[existingIndex] = {
      ...channels[existingIndex],
      ...channelData,
      updatedAt: new Date().toISOString(),
    };
  } else {
    channels.push({
      ...channelData,
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
    });
  }

  fs.writeFileSync(TOKENS_FILE, JSON.stringify(channels, null, 2));
  return channelData;
}

// Get a specific channel by ID
function getChannel(channelId) {
  const channels = getChannels();
  return channels.find((c) => c.channelId === channelId) || null;
}

// Remove a channel
function removeChannel(channelId) {
  let channels = getChannels();
  const removed = channels.find((c) => c.channelId === channelId);
  channels = channels.filter((c) => c.channelId !== channelId);
  fs.writeFileSync(TOKENS_FILE, JSON.stringify(channels, null, 2));
  return removed;
}

// Update tokens for a channel
function updateTokens(channelId, tokens) {
  const channels = getChannels();
  const channel = channels.find((c) => c.channelId === channelId);
  if (channel) {
    channel.tokens = tokens;
    channel.updatedAt = new Date().toISOString();
    fs.writeFileSync(TOKENS_FILE, JSON.stringify(channels, null, 2));
  }
  return channel;
}

module.exports = {
  getChannels,
  saveChannel,
  getChannel,
  removeChannel,
  updateTokens,
};

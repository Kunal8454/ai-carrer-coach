const { google } = require('googleapis');
const fs = require('fs');
const tokenStore = require('./tokenStore');

const SCOPES = [
  'https://www.googleapis.com/auth/youtube.upload',
  'https://www.googleapis.com/auth/youtube.readonly',
];

// Create OAuth2 client
function createOAuth2Client() {
  return new google.auth.OAuth2(
    process.env.CLIENT_ID,
    process.env.CLIENT_SECRET,
    `http://localhost:${process.env.PORT || 3000}/auth/callback`
  );
}

// Generate auth URL
function getAuthUrl() {
  const oauth2Client = createOAuth2Client();
  return oauth2Client.generateAuthUrl({
    access_type: 'offline',
    scope: SCOPES,
    prompt: 'consent select_account', // Force account picker + consent every time
  });
}

// Exchange code for tokens
async function getTokensFromCode(code) {
  const oauth2Client = createOAuth2Client();
  const { tokens } = await oauth2Client.getToken(code);
  return tokens;
}

// Get channel info using tokens
async function getChannelInfo(tokens) {
  const oauth2Client = createOAuth2Client();
  oauth2Client.setCredentials(tokens);

  const youtube = google.youtube({ version: 'v3', auth: oauth2Client });

  const response = await youtube.channels.list({
    part: 'snippet,statistics',
    mine: true,
  });

  if (!response.data.items || response.data.items.length === 0) {
    throw new Error('No YouTube channel found for this account');
  }

  const channel = response.data.items[0];
  return {
    channelId: channel.id,
    title: channel.snippet.title,
    description: channel.snippet.description,
    thumbnail: channel.snippet.thumbnails?.default?.url || '',
    subscriberCount: channel.statistics.subscriberCount || '0',
    videoCount: channel.statistics.videoCount || '0',
  };
}

// Upload video to a specific channel
async function uploadVideo(channelData, videoPath, metadata, onProgress) {
  const oauth2Client = createOAuth2Client();
  oauth2Client.setCredentials(channelData.tokens);

  // Handle token refresh
  oauth2Client.on('tokens', (newTokens) => {
    const updatedTokens = { ...channelData.tokens, ...newTokens };
    tokenStore.updateTokens(channelData.channelId, updatedTokens);
  });

  const youtube = google.youtube({ version: 'v3', auth: oauth2Client });

  const fileSize = fs.statSync(videoPath).size;

  const res = await youtube.videos.insert(
    {
      part: 'snippet,status',
      requestBody: {
        snippet: {
          title: metadata.title || 'Untitled Video',
          description: metadata.description || '',
          tags: metadata.tags ? metadata.tags.split(',').map((t) => t.trim()) : [],
          categoryId: metadata.categoryId || '22', // 22 = People & Blogs
        },
        status: {
          privacyStatus: metadata.privacy || 'private',
          selfDeclaredMadeForKids: false,
        },
      },
      media: {
        body: fs.createReadStream(videoPath),
      },
    },
    {
      onUploadProgress: (evt) => {
        const progress = Math.round((evt.bytesRead / fileSize) * 100);
        if (onProgress) {
          onProgress(progress, evt.bytesRead, fileSize);
        }
      },
    }
  );

  return {
    videoId: res.data.id,
    title: res.data.snippet.title,
    url: `https://www.youtube.com/watch?v=${res.data.id}`,
    channelId: channelData.channelId,
    channelTitle: channelData.title,
  };
}

// Get YouTube video categories
async function getCategories(tokens) {
  const oauth2Client = createOAuth2Client();
  oauth2Client.setCredentials(tokens);

  const youtube = google.youtube({ version: 'v3', auth: oauth2Client });

  const response = await youtube.videoCategories.list({
    part: 'snippet',
    regionCode: 'IN',
  });

  return response.data.items.map((item) => ({
    id: item.id,
    title: item.snippet.title,
  }));
}

module.exports = {
  createOAuth2Client,
  getAuthUrl,
  getTokensFromCode,
  getChannelInfo,
  uploadVideo,
  getCategories,
};

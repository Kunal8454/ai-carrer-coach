const express = require('express');
const router = express.Router();
const youtubeService = require('../services/youtube');
const tokenStore = require('../services/tokenStore');

// Start OAuth2 flow
router.get('/google', (req, res) => {
  try {
    const authUrl = youtubeService.getAuthUrl();
    res.redirect(authUrl);
  } catch (error) {
    console.error('Auth error:', error);
    res.status(500).json({ error: 'Failed to start authentication' });
  }
});

// OAuth2 callback
router.get('/callback', async (req, res) => {
  const { code, error: authError } = req.query;

  if (authError) {
    return res.redirect('/?error=' + encodeURIComponent(authError));
  }

  if (!code) {
    return res.redirect('/?error=' + encodeURIComponent('No authorization code received'));
  }

  try {
    // Exchange code for tokens
    const tokens = await youtubeService.getTokensFromCode(code);

    // Get channel info
    const channelInfo = await youtubeService.getChannelInfo(tokens);

    // Save channel with tokens
    tokenStore.saveChannel({
      ...channelInfo,
      tokens,
    });

    console.log(`✅ Channel connected: ${channelInfo.title} (${channelInfo.channelId})`);
    res.redirect('/?success=' + encodeURIComponent(`Channel "${channelInfo.title}" connected successfully!`));
  } catch (error) {
    console.error('Callback error:', error);
    res.redirect('/?error=' + encodeURIComponent(error.message || 'Authentication failed'));
  }
});

// Get all connected channels
router.get('/channels', (req, res) => {
  try {
    const channels = tokenStore.getChannels();
    // Don't send tokens to frontend
    const safeChannels = channels.map(({ tokens, ...rest }) => rest);
    res.json({ channels: safeChannels });
  } catch (error) {
    console.error('Get channels error:', error);
    res.status(500).json({ error: 'Failed to get channels' });
  }
});

// Remove a connected channel
router.delete('/channels/:channelId', (req, res) => {
  try {
    const removed = tokenStore.removeChannel(req.params.channelId);
    if (removed) {
      console.log(`🗑️ Channel removed: ${removed.title}`);
      res.json({ message: `Channel "${removed.title}" removed`, channel: removed });
    } else {
      res.status(404).json({ error: 'Channel not found' });
    }
  } catch (error) {
    console.error('Remove channel error:', error);
    res.status(500).json({ error: 'Failed to remove channel' });
  }
});

// Get video categories
router.get('/categories', (req, res) => {
  try {
    const channels = tokenStore.getChannels();
    if (channels.length === 0) {
      return res.json({ categories: [] });
    }
    youtubeService
      .getCategories(channels[0].tokens)
      .then((categories) => res.json({ categories }))
      .catch((err) => {
        console.error('Categories error:', err);
        res.json({
          categories: [
            { id: '1', title: 'Film & Animation' },
            { id: '2', title: 'Autos & Vehicles' },
            { id: '10', title: 'Music' },
            { id: '15', title: 'Pets & Animals' },
            { id: '17', title: 'Sports' },
            { id: '20', title: 'Gaming' },
            { id: '22', title: 'People & Blogs' },
            { id: '23', title: 'Comedy' },
            { id: '24', title: 'Entertainment' },
            { id: '25', title: 'News & Politics' },
            { id: '26', title: 'Howto & Style' },
            { id: '27', title: 'Education' },
            { id: '28', title: 'Science & Technology' },
          ],
        });
      });
  } catch (error) {
    res.status(500).json({ error: 'Failed to get categories' });
  }
});

module.exports = router;

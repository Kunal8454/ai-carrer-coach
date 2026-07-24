# YouTube Multi-Channel Uploader

Upload videos to multiple YouTube channels simultaneously with a single click.

## Quick Start

### 1. Google Cloud Setup (One-Time)

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Create a new project (or select an existing one)
3. Go to **APIs & Services** > **Library**
4. Search for **"YouTube Data API v3"** and **Enable** it
5. Go to **APIs & Services** > **Credentials**
6. Click **Create Credentials** > **OAuth 2.0 Client ID**
   - Application type: **Web application**
   - Authorized redirect URIs: `http://localhost:3000/auth/callback`
7. Copy your **Client ID** and **Client Secret**

### 2. OAuth Consent Screen

1. Go to **APIs & Services** > **OAuth consent screen**
2. Choose **External** and create
3. Fill in app name, support email
4. Add scope: `https://www.googleapis.com/auth/youtube.upload`
5. Add your YouTube account emails as **Test Users**

### 3. Configure & Run

```bash
# Copy environment template
copy .env.example .env

# Edit .env with your credentials
# CLIENT_ID=your_client_id_here
# CLIENT_SECRET=your_client_secret_here

# Install dependencies
npm install

# Start the server
npm run dev
```

Then open **http://localhost:3000** in your browser.

### 4. Using the App

1. Click **"Add Channel"** to connect your YouTube channels via Google login
2. Repeat for all channels you want to upload to
3. Select a video file (drag & drop or click to browse)
4. Fill in title, description, tags, category, and privacy
5. Click **"Upload to All Channels"**
6. Watch real-time progress for each channel!

## Important Notes

- **API Quota**: YouTube API has a daily quota of 10,000 units. Each video upload costs ~1,600 units. So you can upload ~6 videos/day with the default quota.
- **Test Users**: Until your app is verified by Google, only accounts added as "Test Users" can use it (max 100 users).
- **Privacy**: Your OAuth tokens are stored locally in the `tokens/` directory. Never share this folder.

# Pulse Chrome Extension

Chrome extension for tracking user activity, blocking distractions, and syncing with the Pulse productivity platform.

## Setup

1. Open Chrome and navigate to `chrome://extensions/`
2. Enable "Developer mode" (toggle in top right)
3. Click "Load unpacked"
4. Select the `chrome-extension` directory

## Features

- **Tab Activity Tracking**: Automatically tracks tabs opened and time spent on each
- **YouTube Video Tracking**: Extracts and tracks YouTube video titles
- **App Blocking**: Blocks social media and other apps during study time
- **Distraction Logging**: Automatically logs when blocked sites are accessed
- **Settings Sync**: Syncs blocked apps and study schedule from the main website

## Configuration

The extension syncs settings from the backend API. Make sure:
- Backend is running on `http://localhost:8000`
- Frontend is running on `http://localhost:3000`
- User is logged in (extension uses same auth token as website)

## Development

- `manifest.json`: Extension configuration and permissions
- `background.js`: Service worker for tab tracking and blocking logic
- `popup.html/js`: Extension popup UI
- `content/youtube-tracker.js`: Content script for YouTube tracking
- `content/blocker.html`: Blocking page shown when sites are blocked
- `storage.js`: Utilities for Chrome storage and API communication


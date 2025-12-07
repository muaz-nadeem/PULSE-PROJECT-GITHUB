import { getAuthToken, setAuthToken, apiRequest, getSettings, saveSettings, queueActivity, queueYouTubeWatch, getActivityData, clearActivityQueues } from './storage.js';

// Tab tracking state
const tabData = new Map(); // tabId -> { url, title, startTime, active }
let currentActiveTabId = null;
let syncInterval = null;
let lastSyncTime = null;

// Initialize extension
chrome.runtime.onInstalled.addListener(async () => {
  console.log("Pulse extension installed");
  await syncSettingsFromBackend();
  startSyncInterval();
});

// Handle extension startup
chrome.runtime.onStartup.addListener(async () => {
  console.log("Pulse extension started");
  await syncSettingsFromBackend();
  startSyncInterval();
});

// Track tab activation
chrome.tabs.onActivated.addListener(async (activeInfo) => {
  await handleTabSwitch(activeInfo.tabId);
});

// Track tab updates (URL changes, title changes)
chrome.tabs.onUpdated.addListener(async (tabId, changeInfo, tab) => {
  if (changeInfo.url) {
    // URL changed, record previous tab activity
    await handleTabSwitch(tabId);
  }
  if (changeInfo.title && tab.active) {
    // Title changed on active tab
    await updateTabData(tabId, tab.url, tab.title);
  }
});

// Track window focus changes
chrome.windows.onFocusChanged.addListener(async (windowId) => {
  if (windowId === chrome.windows.WINDOW_ID_NONE) {
    // All windows lost focus
    await recordActiveTabTime();
  } else {
    // Window gained focus, get active tab
    const tabs = await chrome.tabs.query({ active: true, windowId });
    if (tabs[0]) {
      await handleTabSwitch(tabs[0].id);
    }
  }
});

// Handle tab switch
async function handleTabSwitch(tabId) {
  // Record time spent on previous tab
  await recordActiveTabTime();
  
  // Update current active tab
  currentActiveTabId = tabId;
  
  // Get tab info
  try {
    const tab = await chrome.tabs.get(tabId);
    await updateTabData(tabId, tab.url, tab.title);
  } catch (error) {
    console.error("Error getting tab info:", error);
  }
}

// Update tab data
async function updateTabData(tabId, url, title) {
  if (!url || url.startsWith("chrome://") || url.startsWith("chrome-extension://") || url.startsWith("edge://")) {
    return; // Ignore internal Chrome pages
  }

  const now = Date.now();
  const existingData = tabData.get(tabId);

  if (!existingData || existingData.url !== url) {
    // New URL or new tab
    tabData.set(tabId, {
      url,
      domain: extractDomain(url),
      title: title || "",
      startTime: now,
      active: true
    });
  } else {
    // Update existing tab
    existingData.title = title || existingData.title;
    existingData.active = true;
  }
}

// Record time spent on active tab
async function recordActiveTabTime() {
  if (!currentActiveTabId) return;

  const tabInfo = tabData.get(currentActiveTabId);
  if (!tabInfo) return;

  const now = Date.now();
  const duration = Math.floor((now - tabInfo.startTime) / 1000); // duration in seconds

  if (duration > 0 && tabInfo.url) {
    await queueActivity({
      url: tabInfo.url,
      domain: tabInfo.domain,
      title: tabInfo.title,
      startTime: new Date(tabInfo.startTime).toISOString(),
      endTime: new Date(now).toISOString(),
      durationSeconds: duration
    });
  }

  // Update start time for next session
  tabInfo.startTime = now;
}

// Extract domain from URL
function extractDomain(url) {
  try {
    const urlObj = new URL(url);
    return urlObj.hostname.replace(/^www\./, "");
  } catch (error) {
    return "";
  }
}

// Sync settings from backend
async function syncSettingsFromBackend() {
  try {
    const token = await getAuthToken();
    if (!token) {
      console.log("No auth token, skipping settings sync");
      return;
    }

    // Fetch blocked apps and blocking mode from backend
    const settings = await apiRequest("/users/me");
    
    // Fetch time blocks (study schedule)
    const today = new Date().toISOString().split("T")[0];
    const timeBlocks = await apiRequest(`/time-blocks/?date=${today}`);

    // Transform time blocks to schedule format
    const studySchedule = timeBlocks.map(block => ({
      startTime: block.start_time,
      endTime: block.end_time,
      date: block.date
    }));

    // Get blocked apps from settings (assuming it's stored in user settings)
    // For now, we'll need to create a separate endpoint or use existing blocking-settings
    // For this implementation, we'll fetch from a settings endpoint
    const blockingSettings = await apiRequest("/settings/blocking").catch(() => ({
      blockedApps: [],
      blockingMode: "standard"
    }));

    await saveSettings({
      blockedApps: blockingSettings.blockedApps || [],
      blockingMode: blockingSettings.blockingMode || "standard",
      studySchedule: studySchedule
    });

    console.log("Settings synced from backend");
  } catch (error) {
    console.error("Error syncing settings:", error);
  }
}

// Sync activity data to backend
async function syncActivityToBackend() {
  try {
    const token = await getAuthToken();
    if (!token) {
      return;
    }

    const { activityQueue, youtubeQueue } = await getActivityData();

    // Sync tab activity
    if (activityQueue.length > 0) {
      await apiRequest("/activity/tabs", {
        method: "POST",
        body: JSON.stringify({ activities: activityQueue })
      });
      console.log(`Synced ${activityQueue.length} tab activities`);
    }

    // Sync YouTube history
    if (youtubeQueue.length > 0) {
      for (const watch of youtubeQueue) {
        await apiRequest("/activity/youtube", {
          method: "POST",
          body: JSON.stringify(watch)
        });
      }
      console.log(`Synced ${youtubeQueue.length} YouTube watches`);
    }

    // Clear queues after successful sync
    if (activityQueue.length > 0 || youtubeQueue.length > 0) {
      await clearActivityQueues();
      lastSyncTime = new Date().toISOString();
      // Update lastSync in settings storage
      const settings = await getSettings();
      await saveSettings({ ...settings, lastSync: lastSyncTime });
    }
  } catch (error) {
    console.error("Error syncing activity:", error);
  }
}

// Start periodic sync
function startSyncInterval() {
  if (syncInterval) {
    clearInterval(syncInterval);
  }

  // Sync activity every 5 minutes
  syncInterval = setInterval(async () => {
    await syncActivityToBackend();
    await recordActiveTabTime(); // Update current tab time before sync
  }, 300000); // 5 minutes (300000 ms)

  // Also sync on tab close/unload
  chrome.tabs.onRemoved.addListener(async () => {
    await recordActiveTabTime();
    await syncActivityToBackend();
  });
}

// Setup declarative net request rules for blocking
async function setupBlockingRules() {
  const settings = await getSettings();
  const blockedApps = settings.blockedApps || [];
  
  // Remove existing rules
  const existingRules = await chrome.declarativeNetRequest.getDynamicRules();
  const ruleIds = existingRules.map(rule => rule.id);
  if (ruleIds.length > 0) {
    await chrome.declarativeNetRequest.updateDynamicRules({
      removeRuleIds: ruleIds
    });
  }

  // Create URL patterns for blocked apps
  const appUrlPatterns = {
    "Instagram": ["*://instagram.com/*", "*://*.instagram.com/*", "*://www.instagram.com/*"],
    "Facebook": ["*://facebook.com/*", "*://*.facebook.com/*", "*://www.facebook.com/*"],
    "Twitter": ["*://twitter.com/*", "*://*.twitter.com/*", "*://www.twitter.com/*", "*://x.com/*", "*://*.x.com/*"],
    "TikTok": ["*://tiktok.com/*", "*://*.tiktok.com/*", "*://www.tiktok.com/*"],
    "YouTube": ["*://youtube.com/*", "*://*.youtube.com/*", "*://www.youtube.com/*"],
    "Reddit": ["*://reddit.com/*", "*://*.reddit.com/*", "*://www.reddit.com/*"],
    "Snapchat": ["*://snapchat.com/*", "*://*.snapchat.com/*", "*://www.snapchat.com/*"],
    "Pinterest": ["*://pinterest.com/*", "*://*.pinterest.com/*", "*://www.pinterest.com/*"]
  };

  const rules = [];
  let ruleId = 1;

  for (const app of blockedApps) {
    const patterns = appUrlPatterns[app] || [`*://${app.toLowerCase()}.com/*`, `*://*.${app.toLowerCase()}.com/*`];
    
    for (const pattern of patterns) {
      rules.push({
        id: ruleId++,
        priority: 1,
        action: {
          type: "redirect",
          redirect: {
            extensionPath: "/content/blocker.html"
          }
        },
        condition: {
          urlFilter: pattern,
          resourceTypes: ["main_frame"]
        }
      });
    }
  }

  if (rules.length > 0) {
    await chrome.declarativeNetRequest.updateDynamicRules({
      addRules: rules
    });
  }
}

// Check if current time is within study schedule
async function isStudyTime() {
  const settings = await getSettings();
  const schedule = settings.studySchedule || [];
  
  if (schedule.length === 0) {
    return false; // No schedule means no blocking
  }

  const now = new Date();
  const currentTime = `${String(now.getHours()).padStart(2, "0")}:${String(now.getMinutes()).padStart(2, "0")}`;
  const today = now.toISOString().split("T")[0];

  return schedule.some(block => {
    if (block.date !== today) return false;
    return currentTime >= block.startTime && currentTime <= block.endTime;
  });
}

// Handle messages from content scripts
chrome.runtime.onMessage.addListener(async (message, sender, sendResponse) => {
  if (message.type === "youtube_video_detected") {
    queueYouTubeWatch({
      videoTitle: message.videoTitle,
      videoId: message.videoId || "",
      url: sender.tab.url,
      watchDuration: message.duration || 0
    });
    sendResponse({ success: true });
  } else if (message.type === "blocked_site_accessed") {
    // Log distraction
    logDistraction(message.url, message.domain);
    sendResponse({ success: true });
  } else if (message.type === "auth_token_received") {
    // Token received from login page
    await setAuthToken(message.token);
    // Sync settings after receiving token
    await syncSettingsFromBackend();
    console.log("Auth token received and saved");
    sendResponse({ success: true });
  } else if (message.type === "sync_now") {
    // Manual sync trigger from popup
    await syncSettingsFromBackend();
    await syncActivityToBackend();
    // Update lastSync time
    const settings = await getSettings();
    await saveSettings({ ...settings, lastSync: new Date().toISOString() });
    sendResponse({ success: true });
  }
  return true; // Keep channel open for async response
});

// Log distraction
async function logDistraction(url, domain) {
  try {
    const token = await getAuthToken();
    if (!token) return;

    await apiRequest("/distractions/", {
      method: "POST",
      body: JSON.stringify({
        type: "website",
        source: domain || url,
        duration: 0,
        notes: "Auto-detected blocked site access during study time"
      })
    });
  } catch (error) {
    console.error("Error logging distraction:", error);
  }
}

// Update blocking rules when settings change
chrome.storage.onChanged.addListener((changes, namespace) => {
  if (namespace === "local" && (changes.blockedApps || changes.blockingMode)) {
    setupBlockingRules();
  }
});

// Initialize blocking rules
setupBlockingRules();


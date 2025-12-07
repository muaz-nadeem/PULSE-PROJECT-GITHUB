// Storage utilities for Chrome extension
const API_BASE_URL = "http://localhost:8000/api";

// Get auth token from Chrome storage
export async function getAuthToken() {
  const result = await chrome.storage.local.get(["auth_token"]);
  return result.auth_token || null;
}

// Set auth token in Chrome storage
export async function setAuthToken(token) {
  await chrome.storage.local.set({ auth_token: token });
}

// Remove auth token
export async function removeAuthToken() {
  await chrome.storage.local.remove(["auth_token"]);
}

// Get stored settings
export async function getSettings() {
  const result = await chrome.storage.local.get([
    "blockedApps",
    "blockingMode",
    "studySchedule",
    "lastSync"
  ]);
  return {
    blockedApps: result.blockedApps || [],
    blockingMode: result.blockingMode || "standard",
    studySchedule: result.studySchedule || [],
    lastSync: result.lastSync || null
  };
}

// Save settings
export async function saveSettings(settings) {
  await chrome.storage.local.set({
    blockedApps: settings.blockedApps,
    blockingMode: settings.blockingMode,
    studySchedule: settings.studySchedule,
    lastSync: new Date().toISOString()
  });
}

// API request helper
export async function apiRequest(endpoint, options = {}) {
  const token = await getAuthToken();
  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {})
  };

  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  try {
    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
      ...options,
      headers
    });

    if (!response.ok) {
      if (response.status === 401) {
        // Token expired, remove it
        await removeAuthToken();
        throw new Error("Authentication required");
      }
      const error = await response.json().catch(() => ({ detail: response.statusText }));
      throw new Error(error.detail || `HTTP error! status: ${response.status}`);
    }

    return response.json();
  } catch (error) {
    console.error("API request failed:", error);
    throw error;
  }
}

// Get activity data from local storage
export async function getActivityData() {
  const result = await chrome.storage.local.get(["activityQueue", "youtubeQueue"]);
  return {
    activityQueue: result.activityQueue || [],
    youtubeQueue: result.youtubeQueue || []
  };
}

// Add activity to queue
export async function queueActivity(activity) {
  const { activityQueue } = await getActivityData();
  activityQueue.push({
    ...activity,
    timestamp: new Date().toISOString()
  });
  await chrome.storage.local.set({ activityQueue });
}

// Add YouTube watch to queue
export async function queueYouTubeWatch(watchData) {
  const { youtubeQueue } = await getActivityData();
  youtubeQueue.push({
    ...watchData,
    timestamp: new Date().toISOString()
  });
  await chrome.storage.local.set({ youtubeQueue });
}

// Clear activity queues
export async function clearActivityQueues() {
  await chrome.storage.local.set({
    activityQueue: [],
    youtubeQueue: []
  });
}


import { getAuthToken, removeAuthToken, getSettings, getActivityData, apiRequest } from './storage.js';

// DOM elements
const loggedInDiv = document.getElementById("loggedIn");
const loggedOutDiv = document.getElementById("loggedOut");
const loginButton = document.getElementById("loginButton");

// Elements that only exist when logged in (will be null initially)
let statusText, blockingModeText, blockedAppsCount, studyTimeStatus;
let trackingStatus, queuedActivities, lastSync;
let syncButton, refreshButton, settingsButton, logoutButton;

// Get logged-in elements (only available when logged in)
function getLoggedInElements() {
  if (!statusText) {
    statusText = document.getElementById("statusText");
    blockingModeText = document.getElementById("blockingMode");
    blockedAppsCount = document.getElementById("blockedAppsCount");
    studyTimeStatus = document.getElementById("studyTimeStatus");
    trackingStatus = document.getElementById("trackingStatus");
    queuedActivities = document.getElementById("queuedActivities");
    lastSync = document.getElementById("lastSync");
    syncButton = document.getElementById("syncButton");
    refreshButton = document.getElementById("refreshButton");
    settingsButton = document.getElementById("settingsButton");
    logoutButton = document.getElementById("logoutButton");
  }
}

// Initialize popup
async function init() {
  const token = await getAuthToken();
  
  if (token) {
    loggedInDiv.classList.remove("hidden");
    loggedOutDiv.classList.add("hidden");
    getLoggedInElements(); // Get elements now that they're visible
    setupLoggedInListeners(); // Set up event listeners
    await updateStatus();
  } else {
    loggedInDiv.classList.add("hidden");
    loggedOutDiv.classList.remove("hidden");
    // Reset elements when logged out
    statusText = blockingModeText = blockedAppsCount = studyTimeStatus = null;
    trackingStatus = queuedActivities = lastSync = null;
    syncButton = refreshButton = settingsButton = logoutButton = null;
  }
}

// Update status display
async function updateStatus() {
  // Make sure elements are available
  getLoggedInElements();
  
  if (!statusText || !blockingModeText || !trackingStatus) {
    return; // Elements not available yet
  }
  
  try {
    const settings = await getSettings();
    
    // Update blocking mode
    blockingModeText.textContent = settings.blockingMode.charAt(0).toUpperCase() + settings.blockingMode.slice(1);
    
    // Update blocked apps count
    blockedAppsCount.textContent = settings.blockedApps.length;
    
    // Check if study time is active
    const isActive = await isStudyTimeActive(settings.studySchedule);
    if (isActive) {
      statusText.textContent = "Active";
      statusText.className = "status-value status-active";
      studyTimeStatus.textContent = "Active";
      studyTimeStatus.className = "status-value status-active";
    } else {
      statusText.textContent = "Inactive";
      statusText.className = "status-value status-inactive";
      studyTimeStatus.textContent = "Not active";
      studyTimeStatus.className = "status-value";
    }

    // Update tracking status (always active if logged in)
    trackingStatus.textContent = "Active";
    trackingStatus.className = "status-value status-active";

    // Get activity queue count
    const { activityQueue, youtubeQueue } = await getActivityData();
    const totalQueued = activityQueue.length + youtubeQueue.length;
    queuedActivities.textContent = totalQueued.toString();

    // Update last sync time
    if (settings.lastSync) {
      const syncDate = new Date(settings.lastSync);
      const now = new Date();
      const diffMs = now - syncDate;
      const diffMins = Math.floor(diffMs / 60000);
      
      if (diffMins < 1) {
        lastSync.textContent = "Just now";
      } else if (diffMins < 60) {
        lastSync.textContent = `${diffMins}m ago`;
      } else {
        const diffHours = Math.floor(diffMins / 60);
        lastSync.textContent = `${diffHours}h ago`;
      }
    } else {
      lastSync.textContent = "Never";
    }

    // Verify token is still valid
    try {
      await apiRequest("/users/me");
    } catch (error) {
      // Token invalid, logout
      await handleLogout();
    }
  } catch (error) {
    console.error("Error updating status:", error);
    statusText.textContent = "Error";
    statusText.className = "status-value status-inactive";
  }
}

// Check if study time is active
function isStudyTimeActive(schedule) {
  if (!schedule || schedule.length === 0) {
    return false;
  }

  const now = new Date();
  const currentTime = `${String(now.getHours()).padStart(2, "0")}:${String(now.getMinutes()).padStart(2, "0")}`;
  const today = now.toISOString().split("T")[0];

  return schedule.some(block => {
    if (block.date !== today) return false;
    return currentTime >= block.startTime && currentTime <= block.endTime;
  });
}

// Setup event listeners for logged-in elements
function setupLoggedInListeners() {
  if (!syncButton || !refreshButton || !settingsButton || !logoutButton) {
    return; // Elements not available yet
  }
  
  // Remove existing listeners by cloning elements (simple way to clear listeners)
  // Actually, we'll just check if already set up
  if (syncButton.dataset.listenerSetup) return;
  
  syncButton.dataset.listenerSetup = "true";
  refreshButton.dataset.listenerSetup = "true";
  settingsButton.dataset.listenerSetup = "true";
  logoutButton.dataset.listenerSetup = "true";
  
  // Handle sync button
  syncButton.addEventListener("click", async () => {
    syncButton.textContent = "Syncing...";
    syncButton.disabled = true;

    try {
      // Send message to background script to trigger sync
      chrome.runtime.sendMessage({ type: "sync_now" });
      
      // Wait a bit and refresh status
      setTimeout(async () => {
        await updateStatus();
        syncButton.textContent = "Sync Now";
        syncButton.disabled = false;
      }, 2000);
    } catch (error) {
      console.error("Error syncing:", error);
      syncButton.textContent = "Sync Failed";
      setTimeout(() => {
        syncButton.textContent = "Sync Now";
        syncButton.disabled = false;
      }, 2000);
    }
  });

  // Handle refresh button
  refreshButton.addEventListener("click", async () => {
    refreshButton.textContent = "Refreshing...";
    refreshButton.disabled = true;
    await init();
    if (refreshButton) {
      await updateStatus();
      refreshButton.textContent = "Refresh Status";
      refreshButton.disabled = false;
    }
  });

  // Handle settings button
  settingsButton.addEventListener("click", () => {
    chrome.tabs.create({ url: "http://localhost:3000/settings" });
    window.close();
  });

  // Handle logout button
  logoutButton.addEventListener("click", handleLogout);
}

// Handle logout
async function handleLogout() {
  await removeAuthToken();
  loggedInDiv.classList.add("hidden");
  loggedOutDiv.classList.remove("hidden");
  // Reset logged-in elements
  statusText = blockingModeText = blockedAppsCount = studyTimeStatus = null;
  trackingStatus = queuedActivities = lastSync = null;
  syncButton = refreshButton = settingsButton = logoutButton = null;
}

// Handle login button
if (loginButton) {
  loginButton.addEventListener("click", async () => {
  // Update button to show loading state
  loginButton.textContent = "Opening login page...";
  loginButton.disabled = true;
  
  // Open login page in new tab and clear website's auth token to force login view
  const tab = await chrome.tabs.create({ url: "http://localhost:3000/" });
  
  // Wait for tab to load, then clear auth_token from website's localStorage to force login view
  const clearAuth = async () => {
    try {
      await new Promise(resolve => setTimeout(resolve, 1000)); // Wait for page to load
      
      await chrome.scripting.executeScript({
        target: { tabId: tab.id },
        func: () => {
          // Clear auth token from website's localStorage to force login view
          if (localStorage.getItem("auth_token")) {
            localStorage.removeItem("auth_token");
            // Reload page to show login
            window.location.reload();
          }
        }
      });
    } catch (error) {
      // If injection fails (e.g., page already loaded), try to navigate with query param
      // The content script (auth-token-monitor.js) will detect when user logs in
      console.log("Could not clear auth token, user may need to manually logout");
    }
  };
  
  const listener = (tabId, changeInfo) => {
    if (tabId === tab.id && changeInfo.status === "complete") {
      clearAuth();
      chrome.tabs.onUpdated.removeListener(listener);
    }
  };
  chrome.tabs.onUpdated.addListener(listener);
  
  // Also try after a delay in case tab is already loaded
  setTimeout(clearAuth, 500);
  
  // Update UI to show waiting message
  loggedOutDiv.innerHTML = `
    <p>Login page opened in new tab.</p>
    <p style="font-size: 12px; color: #999; margin-top: 10px;">After logging in, close this popup and reopen it to see your status.</p>
    <button class="button button-primary" id="checkLoginButton" style="margin-top: 15px;">Check Login Status</button>
  `;
  
  // Add check login button
  const checkLoginBtn = document.getElementById("checkLoginButton");
  if (checkLoginBtn) {
    checkLoginBtn.addEventListener("click", async () => {
      checkLoginBtn.textContent = "Checking...";
      await init(); // Re-check auth status
      checkLoginBtn.textContent = "Check Login Status";
    });
  }
  
  // Also listen for storage changes to auto-update
  const storageListener = (changes, namespace) => {
    if (namespace === "local" && changes.auth_token) {
      init(); // Re-initialize when token is detected
      chrome.storage.onChanged.removeListener(storageListener);
    }
  };
  chrome.storage.onChanged.addListener(storageListener);
  
  // Don't close popup - let user close it manually or it will auto-update
  });
}

// Listen for storage changes
chrome.storage.onChanged.addListener((changes, namespace) => {
  if (namespace === "local") {
    if (changes.auth_token) {
      // Token was added/removed - reinitialize popup
      init();
    }
    if (changes.blockedApps || changes.blockingMode || changes.studySchedule) {
      updateStatus();
    }
    // Update tracking status when activity queues change
    if (changes.activityQueue || changes.youtubeQueue || changes.lastSync) {
      updateStatus();
    }
  }
});

// Periodically update status (every 10 seconds) to refresh tracking info
setInterval(() => {
  getAuthToken().then(token => {
    if (token) {
      updateStatus();
    }
  });
}, 10000);

// Initialize on load
init();


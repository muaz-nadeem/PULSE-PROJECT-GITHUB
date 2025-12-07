import { getAuthToken, removeAuthToken, getSettings, apiRequest } from './storage.js';

// DOM elements
const loggedInDiv = document.getElementById("loggedIn");
const loggedOutDiv = document.getElementById("loggedOut");
const statusText = document.getElementById("statusText");
const blockingModeText = document.getElementById("blockingMode");
const blockedAppsCount = document.getElementById("blockedAppsCount");
const studyTimeStatus = document.getElementById("studyTimeStatus");
const syncButton = document.getElementById("syncButton");
const settingsButton = document.getElementById("settingsButton");
const logoutButton = document.getElementById("logoutButton");
const loginButton = document.getElementById("loginButton");

// Initialize popup
async function init() {
  const token = await getAuthToken();
  
  if (token) {
    loggedInDiv.classList.remove("hidden");
    loggedOutDiv.classList.add("hidden");
    await updateStatus();
  } else {
    loggedInDiv.classList.add("hidden");
    loggedOutDiv.classList.remove("hidden");
  }
}

// Update status display
async function updateStatus() {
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

// Handle settings button
settingsButton.addEventListener("click", () => {
  chrome.tabs.create({ url: "http://localhost:3000/settings" });
  window.close();
});

// Handle logout button
async function handleLogout() {
  await removeAuthToken();
  loggedInDiv.classList.add("hidden");
  loggedOutDiv.classList.remove("hidden");
}

logoutButton.addEventListener("click", handleLogout);

// Handle login button
loginButton.addEventListener("click", () => {
  chrome.tabs.create({ url: "http://localhost:3000/login" });
  window.close();
});

// Listen for storage changes
chrome.storage.onChanged.addListener((changes, namespace) => {
  if (namespace === "local" && (changes.auth_token || changes.blockedApps || changes.blockingMode || changes.studySchedule)) {
    init();
  }
});

// Initialize on load
init();


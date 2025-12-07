// Content script to monitor auth token on localhost:3000
// This script runs on the Pulse website and sends the token to the extension

(function() {
  // Function to check and send token
  function checkAndSendToken() {
    try {
      const token = localStorage.getItem("auth_token");
      if (token) {
        chrome.runtime.sendMessage({
          type: "auth_token_received",
          token: token
        }).catch(() => {
          // Ignore errors if extension context is invalidated
        });
      }
    } catch (e) {
      // Ignore errors
    }
  }
  
  // Check immediately on load
  checkAndSendToken();
  
  // Monitor localStorage changes by intercepting setItem
  const originalSetItem = Storage.prototype.setItem;
  Storage.prototype.setItem = function(key, value) {
    originalSetItem.apply(this, arguments);
    if (key === "auth_token" && value) {
      // Small delay to ensure localStorage is updated
      setTimeout(checkAndSendToken, 100);
    }
  };
  
  // Also listen for storage events (in case another tab sets it)
  window.addEventListener("storage", (e) => {
    if (e.key === "auth_token" && e.newValue) {
      checkAndSendToken();
    }
  });
  
  // Poll every 2 seconds as backup (for 1 minute after page load)
  let pollCount = 0;
  const pollInterval = setInterval(() => {
    checkAndSendToken();
    pollCount++;
    if (pollCount >= 30) { // 1 minute
      clearInterval(pollInterval);
    }
  }, 2000);
})();


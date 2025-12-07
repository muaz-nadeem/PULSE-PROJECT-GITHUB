// YouTube video tracking content script
(function() {
  let currentVideoId = null;
  let currentVideoTitle = null;
  let videoStartTime = null;
  let watchTimer = null;

  // Extract video ID from URL
  function getVideoId() {
    const urlParams = new URLSearchParams(window.location.search);
    return urlParams.get("v");
  }

  // Extract video title from page
  function getVideoTitle() {
    // Try multiple selectors for YouTube's dynamic DOM
    const selectors = [
      "h1.ytd-watch-metadata yt-formatted-string",
      "h1.ytd-video-primary-info-renderer",
      ".ytp-title-link",
      "h1.title.style-scope.ytd-video-primary-info-renderer"
    ];

    for (const selector of selectors) {
      const element = document.querySelector(selector);
      if (element) {
        return element.textContent.trim();
      }
    }

    // Fallback to page title
    return document.title.replace(" - YouTube", "").trim();
  }

  // Track video
  function trackVideo() {
    const videoId = getVideoId();
    
    if (!videoId) {
      // Not on a video page
      if (currentVideoId) {
        // Video ended, send watch data
        sendVideoWatch();
        currentVideoId = null;
        currentVideoTitle = null;
      }
      return;
    }

    if (videoId === currentVideoId) {
      // Same video, update watch duration
      return;
    }

    // New video detected
    if (currentVideoId) {
      // Send previous video watch data
      sendVideoWatch();
    }

    // Start tracking new video
    currentVideoId = videoId;
    currentVideoTitle = getVideoTitle();
    videoStartTime = Date.now();

    // Send initial video detection
    chrome.runtime.sendMessage({
      type: "youtube_video_detected",
      videoId: currentVideoId,
      videoTitle: currentVideoTitle,
      duration: 0
    });

    // Start watch timer
    if (watchTimer) {
      clearInterval(watchTimer);
    }

    watchTimer = setInterval(() => {
      if (currentVideoId) {
        const duration = Math.floor((Date.now() - videoStartTime) / 1000);
        chrome.runtime.sendMessage({
          type: "youtube_video_detected",
          videoId: currentVideoId,
          videoTitle: currentVideoTitle,
          duration: duration
        });
      }
    }, 10000); // Update every 10 seconds
  }

  // Send video watch data
  function sendVideoWatch() {
    if (!currentVideoId || !videoStartTime) return;

    const duration = Math.floor((Date.now() - videoStartTime) / 1000);
    
    chrome.runtime.sendMessage({
      type: "youtube_video_detected",
      videoId: currentVideoId,
      videoTitle: currentVideoTitle,
      duration: duration
    });

    // Reset
    currentVideoId = null;
    currentVideoTitle = null;
    videoStartTime = null;

    if (watchTimer) {
      clearInterval(watchTimer);
      watchTimer = null;
    }
  }

  // Monitor URL changes (SPA navigation)
  let lastUrl = location.href;
  new MutationObserver(() => {
    const url = location.href;
    if (url !== lastUrl) {
      lastUrl = url;
      // Small delay to let DOM update
      setTimeout(trackVideo, 1000);
    }
  }).observe(document, { subtree: true, childList: true });

  // Initial track
  setTimeout(trackVideo, 2000);

  // Also track on page visibility changes (user switches tabs)
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) {
      // Page hidden, pause tracking
      if (currentVideoId && videoStartTime) {
        sendVideoWatch();
      }
    } else {
      // Page visible, resume tracking
      trackVideo();
    }
  });

  // Track before page unload
  window.addEventListener("beforeunload", () => {
    if (currentVideoId) {
      sendVideoWatch();
    }
  });
})();


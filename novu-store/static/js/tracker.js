// Behaviour tracker — sends events to backend

const eventQueue = [];
let flushTimer = null;

function trackEvent(type, data = {}) {
  const event = {
    type,
    data: {
      ...data,
      page: window.location.pathname,
      timestamp: Date.now()
    }
  };
  eventQueue.push(event);

  // Debounce flush — send after 2 seconds of inactivity
  clearTimeout(flushTimer);
  flushTimer = setTimeout(flushEvents, 2000);
}

async function flushEvents() {
  if (eventQueue.length === 0) return;

  const events = eventQueue.splice(0, eventQueue.length);
  const sessionId = getSessionId();

  try {
    await fetch('/api/sessions/events', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        session_id: sessionId,
        events: events
      })
    });
  } catch (err) {
    console.error('Failed to flush events:', err);
  }
}

// Track scroll depth
let maxScroll = 0;
window.addEventListener('scroll', () => {
  const scrollPct = window.scrollY / (document.body.scrollHeight - window.innerHeight);
  if (scrollPct > maxScroll) {
    maxScroll = scrollPct;
  }
});

// Track page dwell time
const pageStartTime = Date.now();

// Flush on page leave
window.addEventListener('beforeunload', () => {
  const dwellMs = Date.now() - pageStartTime;
  trackEvent('dwell', {
    element: 'page',
    duration_ms: dwellMs,
    max_scroll_depth: Math.round(maxScroll * 100)
  });
  flushEvents();
});

// Track page view
trackEvent('page_view', {
  page: window.location.pathname,
  referrer: document.referrer
});
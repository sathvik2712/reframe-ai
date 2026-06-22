// Session management — runs on every page
function getSessionId() {
  let sessionId = localStorage.getItem('novu_session_id');
  if (!sessionId) {
    sessionId = 'sess_' + Math.random().toString(36).substr(2, 9) + '_' + Date.now();
    localStorage.setItem('novu_session_id', sessionId);
    // Register session with backend
    fetch('/api/sessions', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ session_id: sessionId })
    });
  }
  return sessionId;
}

// Initialise session on page load
const SESSION_ID = getSessionId();
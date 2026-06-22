(function() {
  'use strict';

  // ── Config ──
  const REFRAME_API = 'http://localhost:8000/api';
  const SCORE_INTERVAL = 5000; // score every 5 seconds
  const MIN_CONFIDENCE = 0.6;  // minimum confidence to apply variant

  // ── State ──
  let sessionId = localStorage.getItem('novu_session_id');
  let vector = {
    decision_speed: 0.5,
    information_need: 0.5,
    visual_preference: 0.5,
    price_sensitivity: 0.5,
    trust_requirement: 0.5,
    session_depth: 0.5,
    exploration_style: 0.5
  };
  let currentPersona = null;
  let currentVariant = null;
  let pageStartTime = Date.now();
  let scrollDepth = 0;
  let clickCount = 0;
  let dwellTimes = {};
  let pageCount = parseInt(sessionStorage.getItem('rf_page_count') || '1');
  let searchUsed = sessionStorage.getItem('rf_search') === 'true';
  let filterUsed = sessionStorage.getItem('rf_filter') === 'true';

  // ── Scoring Functions ──

  function updateVector() {
    const timeOnPage = (Date.now() - pageStartTime) / 1000;

    // decision_speed — inverse of time on page
    vector.decision_speed = Math.max(0, Math.min(1,
      1.0 - Math.min(timeOnPage / 60, 1.0)
    ));

    // session_depth — based on pages visited
    vector.session_depth = Math.min(1.0, pageCount / 8);

    // exploration_style — low if search used, high if browsing
    if (searchUsed) {
      vector.exploration_style = Math.max(0, vector.exploration_style - 0.1);
    }

    // price_sensitivity — boosted if filter used
    if (filterUsed) {
      vector.price_sensitivity = Math.min(1, vector.price_sensitivity + 0.15);
    }

    // scroll depth → information_need
    vector.information_need = Math.max(vector.information_need,
      Math.min(1.0, scrollDepth * 1.2)
    );

    // visual_preference — based on image dwells
    if (dwellTimes['product-image']) {
      const imgDwell = dwellTimes['product-image'] / 1000;
      vector.visual_preference = Math.min(1.0, 0.5 + imgDwell / 10);
    }

    // trust_requirement — based on review dwells
    if (dwellTimes['reviews']) {
      vector.trust_requirement = Math.min(1.0, 0.5 + dwellTimes['reviews'] / 10000);
    }

    updatePill();
  }

  // ── Event Listeners ──

  // Scroll tracking
  window.addEventListener('scroll', function() {
    const depth = window.scrollY / Math.max(1, document.body.scrollHeight - window.innerHeight);
    scrollDepth = Math.max(scrollDepth, depth);
  });

  // Click tracking
  document.addEventListener('click', function(e) {
    clickCount++;
    const target = e.target;

    // Detect search usage
    if (target.id === 'search-input' || target.closest('.search-bar')) {
      searchUsed = true;
      sessionStorage.setItem('rf_search', 'true');
      vector.exploration_style = Math.max(0, vector.exploration_style - 0.2);
    }

    // Detect filter usage
    if (target.id === 'filter-category' || target.closest('.sidebar')) {
      filterUsed = true;
      sessionStorage.setItem('rf_filter', 'true');
      vector.price_sensitivity = Math.min(1, vector.price_sensitivity + 0.2);
    }

    // Detect review tab click
    if (target.textContent && target.textContent.includes('Reviews')) {
      vector.trust_requirement = Math.min(1, vector.trust_requirement + 0.2);
      startDwell('reviews');
    }

    // Detect specs tab click
    if (target.textContent && target.textContent.includes('Spec')) {
      vector.information_need = Math.min(1, vector.information_need + 0.2);
    }

    // Detect add to cart — impulse signal
    if (target.textContent && target.textContent.includes('Add to Cart')) {
      vector.decision_speed = Math.min(1, vector.decision_speed + 0.1);
    }

    updateVector();
  });

  // Hover/dwell tracking on images
  document.addEventListener('mouseover', function(e) {
    const img = e.target.closest('img');
    if (img) {
      startDwell('product-image');
      vector.visual_preference = Math.min(1, vector.visual_preference + 0.05);
    }
  });

  document.addEventListener('mouseout', function(e) {
    const img = e.target.closest('img');
    if (img) endDwell('product-image');
  });

  function startDwell(element) {
    if (!dwellTimes[element + '_start']) {
      dwellTimes[element + '_start'] = Date.now();
    }
  }

  function endDwell(element) {
    if (dwellTimes[element + '_start']) {
      const duration = Date.now() - dwellTimes[element + '_start'];
      dwellTimes[element] = (dwellTimes[element] || 0) + duration;
      delete dwellTimes[element + '_start'];
    }
  }

  // ── Persona Inference ──

  async function inferPersona() {
    if (!sessionId) return;

    updateVector();

    try {
      const res = await fetch(`${REFRAME_API}/reframe/infer`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ...vector, session_id: sessionId })
      });

      const data = await res.json();

      if (data.confidence >= MIN_CONFIDENCE) {
        if (data.persona !== currentPersona) {
          currentPersona = data.persona;
          currentVariant = data.variant;
          applyVariant(data.persona, data.variant, data.confidence);
        }
        updatePill(data.persona, data.confidence, data.variant);
      }
    } catch(e) {
      console.log('[Reframe] Inference error:', e);
    }
  }

  // ── UI Variant Application ──

  function applyVariant(persona, variant, confidence) {
    // Remove existing reframe styles
    const existing = document.getElementById('reframe-styles');
    if (existing) existing.remove();

    const style = document.createElement('style');
    style.id = 'reframe-styles';

    let css = '';

    if (persona === 'impulse') {
      // Large CTA, minimal info, urgency
      css = `
        .btn-primary { background: #e17055 !important; font-size: 1.1rem !important; padding: 1rem 2rem !important; }
        .product-description { display: none !important; }
        .specs-table { display: none !important; }
        .product-card { border: 2px solid #e17055 !important; }
      `;
    } else if (persona === 'researcher') {
      // Show all info, muted CTA
      css = `
        .btn-primary { background: #0984e3 !important; }
        .product-description { display: block !important; font-size: 1rem !important; }
        .tab-btn[onclick*="specs"] { font-weight: 900 !important; color: #0984e3 !important; }
      `;
    } else if (persona === 'deal_hunter') {
      // Highlight prices and discounts
      css = `
        .btn-primary { background: #00b894 !important; }
        .price { font-size: 1.4rem !important; color: #00b894 !important; font-weight: 900 !important; }
        .original-price { display: inline !important; font-size: 1rem !important; }
        .discount-badge { display: inline !important; font-size: 1rem !important; padding: 0.3rem 0.6rem !important; }
        .product-card { position: relative !important; }
      `;
    } else if (persona === 'browser') {
      // Big images, visual layout
      css = `
        .btn-primary { background: #6c5ce7 !important; }
        .product-card img { height: 260px !important; }
        .product-grid { grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)) !important; }
      `;
    } else if (persona === 'gift_buyer') {
      // Warm, trust-focused
      css = `
        .btn-primary { background: #fd79a8 !important; }
        .verified-badge { display: inline !important; font-size: 0.9rem !important; }
        .review-card { border-color: #fd79a8 !important; }
      `;
    } else if (persona === 'loyalist') {
      // Familiar, efficient layout
      css = `
        .btn-primary { background: #fdcb6e !important; color: #1a1a1a !important; }
        .product-grid { grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)) !important; }
      `;
    }

    style.textContent = css;
    document.head.appendChild(style);

    console.log(`[Reframe] Applied variant: ${persona} (${Math.round(confidence * 100)}% confidence)`);
  }

  // ── Floating Pill UI ──

  function createPill() {
    const pill = document.createElement('div');
    pill.id = 'reframe-pill';
    pill.style.cssText = `
      position: fixed;
      bottom: 1.5rem;
      left: 1.5rem;
      background: #1a1a1a;
      color: white;
      padding: 0.75rem 1.25rem;
      border-radius: 50px;
      font-size: 0.8rem;
      font-family: monospace;
      z-index: 99999;
      cursor: pointer;
      box-shadow: 0 4px 20px rgba(0,0,0,0.3);
      transition: all 0.3s ease;
      min-width: 200px;
    `;
    pill.innerHTML = `<span>🧠 Reframe: detecting...</span>`;
    pill.title = 'Click to see vector scores';
    pill.addEventListener('click', togglePanel);
    document.body.appendChild(pill);
    return pill;
  }

  function updatePill(persona, confidence, variant) {
    const pill = document.getElementById('reframe-pill') || createPill();
    if (persona) {
      const pct = Math.round((confidence || 0) * 100);
      const color = variant ? variant.color : '#1a1a1a';
      pill.style.background = color;
      pill.innerHTML = `🧠 <strong>${persona}</strong> · ${pct}%`;
    } else {
      pill.innerHTML = `🧠 Reframe: scoring...`;
    }
  }

  // ── Debug Panel ──

  function togglePanel() {
    let panel = document.getElementById('reframe-panel');
    if (panel) { panel.remove(); return; }

    panel = document.createElement('div');
    panel.id = 'reframe-panel';
    panel.style.cssText = `
      position: fixed;
      bottom: 5rem;
      left: 1.5rem;
      background: #1a1a1a;
      color: white;
      padding: 1.25rem;
      border-radius: 16px;
      font-size: 0.8rem;
      font-family: monospace;
      z-index: 99999;
      min-width: 280px;
      box-shadow: 0 8px 32px rgba(0,0,0,0.4);
    `;

    const dims = Object.entries(vector).map(([k, v]) => {
      const pct = Math.round(v * 100);
      const bar = '█'.repeat(Math.round(v * 10)) + '░'.repeat(10 - Math.round(v * 10));
      return `<div style="margin:0.4rem 0">
        <span style="display:inline-block;width:140px;color:#aaa">${k}</span>
        <span style="color:#4ecdc4">${bar}</span>
        <span style="margin-left:0.5rem">${pct}</span>
      </div>`;
    }).join('');

    panel.innerHTML = `
      <div style="font-weight:bold;margin-bottom:1rem;font-size:0.9rem">
        🧠 Reframe Debug
        <span style="float:right;cursor:pointer" onclick="document.getElementById('reframe-panel').remove()">✕</span>
      </div>
      <div style="margin-bottom:0.75rem;color:#fdcb6e">Persona: <strong>${currentPersona || 'detecting...'}</strong></div>
      ${dims}
      <div style="margin-top:1rem;color:#aaa;font-size:0.75rem">Session: ${sessionId || 'none'}</div>
    `;

    document.body.appendChild(panel);
  }

  // ── Page count tracking ──
  sessionStorage.setItem('rf_page_count', pageCount + 1);

  // ── Init ──
  createPill();
  setInterval(inferPersona, SCORE_INTERVAL);

  // Run once after 3 seconds
  setTimeout(inferPersona, 3000);

  console.log('[Reframe SDK] Initialised on', window.location.pathname);

})();
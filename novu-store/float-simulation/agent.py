import requests
import json
import random
import uuid
from datetime import datetime

OLLAMA_URL = "http://localhost:11434/api/generate"
NOVU_API = "http://localhost:8000/api"

# ── Persona definitions ──
PERSONAS = {
    "browser":      {"decision_speed": 0.2, "information_need": 0.4, "visual_preference": 0.85, "price_sensitivity": 0.3, "trust_requirement": 0.4, "session_depth": 0.6, "exploration_style": 0.85},
    "researcher":   {"decision_speed": 0.2, "information_need": 0.9, "visual_preference": 0.3, "price_sensitivity": 0.5, "trust_requirement": 0.85, "session_depth": 0.7, "exploration_style": 0.4},
    "impulse":      {"decision_speed": 0.9, "information_need": 0.15, "visual_preference": 0.5, "price_sensitivity": 0.15, "trust_requirement": 0.2, "session_depth": 0.2, "exploration_style": 0.5},
    "deal_hunter":  {"decision_speed": 0.5, "information_need": 0.4, "visual_preference": 0.3, "price_sensitivity": 0.9, "trust_requirement": 0.35, "session_depth": 0.6, "exploration_style": 0.5},
    "loyalist":     {"decision_speed": 0.6, "information_need": 0.5, "visual_preference": 0.4, "price_sensitivity": 0.4, "trust_requirement": 0.6, "session_depth": 0.9, "exploration_style": 0.15},
    "gift_buyer":   {"decision_speed": 0.5, "information_need": 0.3, "visual_preference": 0.6, "price_sensitivity": 0.4, "trust_requirement": 0.8, "session_depth": 0.5, "exploration_style": 0.5},
}

def generate_vector():
    """Generate a random behaviour vector with slight persona bias."""
    persona_name = random.choice(list(PERSONAS.keys()))
    base = PERSONAS[persona_name]
    vector = {}
    for key, val in base.items():
        # Add noise ±0.2
        noise = random.uniform(-0.2, 0.2)
        vector[key] = round(max(0.0, min(1.0, val + noise)), 2)
    return persona_name, vector

def infer_persona(vector):
    """Find closest persona by Euclidean distance."""
    best = None
    best_dist = float('inf')
    for name, anchor in PERSONAS.items():
        dist = sum((vector[k] - anchor[k]) ** 2 for k in anchor) ** 0.5
        if dist < best_dist:
            best_dist = dist
            best = name
    confidence = round(max(0.0, 1.0 - best_dist / 3.0), 2)
    return best, confidence

def build_system_prompt(vector):
    """Build LLM system prompt from behaviour vector."""
    ds = vector["decision_speed"]
    inf = vector["information_need"]
    vp = vector["visual_preference"]
    ps = vector["price_sensitivity"]
    tr = vector["trust_requirement"]
    sd = vector["session_depth"]
    es = vector["exploration_style"]

    behaviours = []

    if ds > 0.7:
        behaviours.append("You make decisions very quickly. Short dwells, fast scrolls, quick clicks.")
    elif ds < 0.3:
        behaviours.append("You browse very slowly. Long dwells, reads everything carefully.")

    if inf > 0.7:
        behaviours.append("You read product descriptions, specs, and reviews in detail.")
    elif inf < 0.3:
        behaviours.append("You skip descriptions. You go straight to price and add to cart.")

    if vp > 0.7:
        behaviours.append("You dwell on product images. Images influence your decision.")
    elif vp < 0.3:
        behaviours.append("You skip images and go straight to text and price.")

    if ps > 0.7:
        behaviours.append("You are very price sensitive. You look for discounts and compare prices.")
    elif ps < 0.3:
        behaviours.append("You don't care about price. You add to cart without checking price.")

    if tr > 0.7:
        behaviours.append("You read reviews carefully and check ratings before buying.")
    elif tr < 0.3:
        behaviours.append("You skip reviews entirely. You convert quickly.")

    if sd > 0.7:
        behaviours.append("You browse many products across multiple categories.")
    elif sd < 0.3:
        behaviours.append("You visit only 1-2 products before deciding.")

    if es > 0.7:
        behaviours.append("You browse randomly. No search. You discover through the grid.")
    elif es < 0.3:
        behaviours.append("You use search directly. You know what you want.")

    return "\n".join(behaviours)

def call_mistral(system_prompt, page_context, products):
    """Call Ollama Mistral to generate agent events."""
    product_list = "\n".join([f"- ID:{p['id']} {p['name']} £{p['price']}" for p in products[:6]])

    prompt = f"""You are a simulated online shopper with these behavioural traits:
{system_prompt}

You are currently on the {page_context} page of an online store.
Available products:
{product_list}

Generate realistic browser events for this page visit.
Respond ONLY with valid JSON in this exact format:
{{
  "events": [
    {{"type": "scroll", "speed": 5, "depth": 0.6, "duration_ms": 2000}},
    {{"type": "dwell", "element": "product-image", "duration_ms": 3000}},
    {{"type": "click", "target": "product-card", "product_id": 1}},
    {{"type": "navigate", "to": "product_detail"}}
  ],
  "decision": "continue"
}}

Rules:
- decision must be one of: continue, bounce, convert
- navigate.to must be one of: home, shop, product_detail, cart, checkout, bounce
- Include 3-6 events total
- Base events on your behavioural traits above
- Only output raw JSON, no explanation"""

    payload = {
        "model": "mistral",
        "prompt": prompt,
        "stream": False
    }

    try:
        res = requests.post(OLLAMA_URL, json=payload, timeout=60)
        if res.status_code == 200:
            raw = res.json()["response"].strip()
            # Clean up response
            if "```json" in raw:
                raw = raw.split("```json")[1].split("```")[0].strip()
            elif "```" in raw:
                raw = raw.split("```")[1].split("```")[0].strip()
            return json.loads(raw)
    except Exception as e:
        print(f"  ⚠️  Mistral error: {e}")

    # Fallback events if LLM fails
    return {
        "events": [
            {"type": "scroll", "speed": 5, "depth": 0.5, "duration_ms": 2000},
            {"type": "click", "target": "product-card", "product_id": random.randint(1, 12)},
            {"type": "navigate", "to": "product_detail"}
        ],
        "decision": "continue"
    }

def create_session(session_id):
    """Create a session in the Novu Store backend."""
    requests.post(f"{NOVU_API}/sessions", json={"session_id": session_id})

def send_events(session_id, events):
    """Send events to Novu Store backend."""
    formatted = [{"type": e["type"], "data": e} for e in events]
    requests.post(f"{NOVU_API}/sessions/events", json={
        "session_id": session_id,
        "events": formatted
    })

def add_to_cart(session_id, product_id):
    """Add product to cart."""
    requests.post(f"{NOVU_API}/cart", json={
        "session_id": session_id,
        "product_id": product_id,
        "quantity": 1
    })

def place_order(session_id):
    """Place order to convert session."""
    res = requests.post(f"{NOVU_API}/orders", json={
        "session_id": session_id,
        "name": "Agent User",
        "email": "agent@simulation.com",
        "address": "123 Sim Street"
    })
    return res.status_code == 200

def run_agent(agent_id, verbose=True):
    """Run a single agent session."""
    session_id = f"agent_{agent_id}_{uuid.uuid4().hex[:8]}"
    actual_persona, vector = generate_vector()
    inferred_persona, confidence = infer_persona(vector)
    system_prompt = build_system_prompt(vector)

    if verbose:
        print(f"\n{'='*50}")
        print(f"Agent {agent_id} | Actual: {actual_persona} | Inferred: {inferred_persona} ({confidence})")
        print(f"Vector: {vector}")

    # Create session
    create_session(session_id)
    start_time = datetime.utcnow()

    # Track session data
    pages_visited = []
    all_events = []
    converted = False
    drop_off_page = "home"
    add_to_cart_count = 0
    search_used = False
    filter_used = False
    compare_used = False
    reviews_read = False
    current_product_id = None

    # Get products
    products = requests.get(f"{NOVU_API}/products").json()

    # Agent journey — max 8 page visits
    current_page = "shop"
    for step in range(4):
        pages_visited.append(current_page)
        drop_off_page = current_page

        if verbose:
            print(f"  → Page: {current_page}")

        # Get LLM decision
        result = call_mistral(system_prompt, current_page, products)
        events = result.get("events", [])
        decision = result.get("decision", "continue")

        # Process events
        for e in events:
            all_events.append(e)
            if e.get("type") == "search":
                search_used = True
            if e.get("type") == "click" and e.get("target") == "filter":
                filter_used = True
            if e.get("type") == "click" and e.get("target") == "compare":
                compare_used = True
            if e.get("type") == "dwell" and e.get("element") == "reviews":
                reviews_read = True
            if e.get("type") == "click" and e.get("target") == "add-to-cart":
                add_to_cart_count += 1
                pid = e.get("product_id", random.randint(1, 12))
                add_to_cart(session_id, pid)
                current_product_id = pid

        # Send events to backend
        send_events(session_id, events)

        # Navigate
        navigate_event = next((e for e in events if e.get("type") == "navigate"), None)
        next_page = navigate_event.get("to", "bounce") if navigate_event else "bounce"

        if verbose:
            print(f"     Events: {len(events)} | Decision: {decision} | Next: {next_page}")

        # Handle navigation
        if decision == "bounce" or next_page == "bounce":
            break
        elif decision == "convert" or next_page == "checkout":
            # Add something to cart if empty
            if add_to_cart_count == 0:
                pid = random.randint(1, 12)
                add_to_cart(session_id, pid)
                add_to_cart_count += 1
            converted = place_order(session_id)
            drop_off_page = "order_confirmed" if converted else "checkout"
            break
        elif next_page == "cart":
            current_page = "cart"
        elif next_page == "product_detail":
            current_page = "product_detail"
        elif next_page == "shop":
            current_page = "shop"
        elif next_page == "home":
            current_page = "home"
        else:
            break

    end_time = datetime.utcnow()
    duration_ms = int((end_time - start_time).total_seconds() * 1000)

    # Build session record
    record = {
        "session_id": session_id,
        "agent_id": agent_id,
        "vector_decision_speed": vector["decision_speed"],
        "vector_information_need": vector["information_need"],
        "vector_visual_preference": vector["visual_preference"],
        "vector_price_sensitivity": vector["price_sensitivity"],
        "vector_trust_requirement": vector["trust_requirement"],
        "vector_session_depth": vector["session_depth"],
        "vector_exploration_style": vector["exploration_style"],
        "actual_persona": actual_persona,
        "inferred_persona": inferred_persona,
        "inference_confidence": confidence,
        "ui_variant_served": "default",
        "converted": converted,
        "session_duration_ms": duration_ms,
        "pages_visited": len(pages_visited),
        "total_events": len(all_events),
        "drop_off_page": drop_off_page,
        "add_to_cart_count": add_to_cart_count,
        "search_used": search_used,
        "filter_used": filter_used,
        "compare_used": compare_used,
        "reviews_read": reviews_read,
        "timestamp": start_time.isoformat()
    }

    if verbose:
        print(f"  ✅ Converted: {converted} | Pages: {len(pages_visited)} | Events: {len(all_events)}")

    return record

if __name__ == "__main__":
    print("Running single agent test...")
    record = run_agent(agent_id=1, verbose=True)
    print(f"\n📊 Session Record:")
    print(json.dumps(record, indent=2))
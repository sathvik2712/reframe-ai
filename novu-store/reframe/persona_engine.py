from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
import math

router = APIRouter()

# Persona anchor vectors
PERSONAS = {
    "browser":      {"decision_speed": 0.2, "information_need": 0.4, "visual_preference": 0.85, "price_sensitivity": 0.3,  "trust_requirement": 0.4,  "session_depth": 0.6, "exploration_style": 0.85},
    "researcher":   {"decision_speed": 0.2, "information_need": 0.9, "visual_preference": 0.3,  "price_sensitivity": 0.5,  "trust_requirement": 0.85, "session_depth": 0.7, "exploration_style": 0.4},
    "impulse":      {"decision_speed": 0.9, "information_need": 0.15,"visual_preference": 0.5,  "price_sensitivity": 0.15, "trust_requirement": 0.2,  "session_depth": 0.2, "exploration_style": 0.5},
    "deal_hunter":  {"decision_speed": 0.5, "information_need": 0.4, "visual_preference": 0.3,  "price_sensitivity": 0.9,  "trust_requirement": 0.35, "session_depth": 0.6, "exploration_style": 0.5},
    "loyalist":     {"decision_speed": 0.6, "information_need": 0.5, "visual_preference": 0.4,  "price_sensitivity": 0.4,  "trust_requirement": 0.6,  "session_depth": 0.9, "exploration_style": 0.15},
    "gift_buyer":   {"decision_speed": 0.5, "information_need": 0.3, "visual_preference": 0.6,  "price_sensitivity": 0.4,  "trust_requirement": 0.8,  "session_depth": 0.5, "exploration_style": 0.5},
}

# UI variant config per persona
VARIANTS = {
    "browser":     {"layout": "visual",    "show_images": True,  "show_price": False, "show_reviews": False, "cta_text": "Explore",       "color": "#6c5ce7"},
    "researcher":  {"layout": "detailed",  "show_images": False, "show_price": True,  "show_reviews": True,  "cta_text": "Learn More",     "color": "#0984e3"},
    "impulse":     {"layout": "minimal",   "show_images": True,  "show_price": True,  "show_reviews": False, "cta_text": "Buy Now",        "color": "#e17055"},
    "deal_hunter": {"layout": "price",     "show_images": False, "show_price": True,  "show_reviews": False, "cta_text": "Get Best Price", "color": "#00b894"},
    "loyalist":    {"layout": "standard",  "show_images": True,  "show_price": True,  "show_reviews": True,  "cta_text": "Shop Again",     "color": "#fdcb6e"},
    "gift_buyer":  {"layout": "gift",      "show_images": True,  "show_price": False, "show_reviews": True,  "cta_text": "Perfect Gift",   "color": "#fd79a8"},
}

class VectorInput(BaseModel):
    decision_speed: float = 0.5
    information_need: float = 0.5
    visual_preference: float = 0.5
    price_sensitivity: float = 0.5
    trust_requirement: float = 0.5
    session_depth: float = 0.5
    exploration_style: float = 0.5
    session_id: Optional[str] = None

def infer_persona(vector: dict) -> tuple:
    best = None
    best_dist = float('inf')
    for name, anchor in PERSONAS.items():
        dist = math.sqrt(sum((vector.get(k, 0.5) - anchor[k]) ** 2 for k in anchor))
        if dist < best_dist:
            best_dist = dist
            best = name
    confidence = round(max(0.0, 1.0 - best_dist / 3.0), 2)
    return best, confidence

@router.post("/reframe/infer")
def infer(vector: VectorInput):
    v = vector.dict(exclude={"session_id"})
    persona, confidence = infer_persona(v)
    variant = VARIANTS[persona]
    return {
        "persona": persona,
        "confidence": confidence,
        "variant": variant,
        "session_id": vector.session_id
    }

@router.get("/reframe/personas")
def get_personas():
    return PERSONAS

@router.get("/reframe/variants")
def get_variants():
    return VARIANTS
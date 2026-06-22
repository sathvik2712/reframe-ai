from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import get_db
import models

router = APIRouter()

@router.get("/analytics/overview")
def get_overview(db: Session = Depends(get_db)):
    total_sessions = db.query(models.Session).count()
    converted = db.query(models.Session).filter(
        models.Session.converted == True
    ).count()
    total_orders = db.query(models.Order).count()
    total_events = db.query(models.Event).count()
    total_revenue = db.query(func.sum(models.Order.total)).scalar() or 0.0

    conversion_rate = round((converted / total_sessions * 100), 2) if total_sessions > 0 else 0.0

    return {
        "total_sessions": total_sessions,
        "converted_sessions": converted,
        "conversion_rate_pct": conversion_rate,
        "total_orders": total_orders,
        "total_events": total_events,
        "total_revenue": round(total_revenue, 2)
    }

@router.get("/analytics/personas")
def get_persona_breakdown(db: Session = Depends(get_db)):
    sessions = db.query(models.Session).all()
    breakdown = {}

    for s in sessions:
        persona = s.persona or "unknown"
        if persona not in breakdown:
            breakdown[persona] = {"count": 0, "converted": 0}
        breakdown[persona]["count"] += 1
        if s.converted:
            breakdown[persona]["converted"] += 1

    result = []
    for persona, data in breakdown.items():
        rate = round((data["converted"] / data["count"] * 100), 2) if data["count"] > 0 else 0.0
        result.append({
            "persona": persona,
            "session_count": data["count"],
            "conversions": data["converted"],
            "conversion_rate_pct": rate
        })

    return result

@router.get("/analytics/events/summary")
def get_event_summary(db: Session = Depends(get_db)):
    events = db.query(models.Event).all()
    summary = {}

    for e in events:
        if e.type not in summary:
            summary[e.type] = 0
        summary[e.type] += 1

    return summary

@router.get("/analytics/products/popular")
def get_popular_products(db: Session = Depends(get_db)):
    products = db.query(models.Product).order_by(
        models.Product.popularity_score.desc()
    ).limit(5).all()

    return [
        {
            "id": p.id,
            "name": p.name,
            "category": p.category,
            "popularity_score": p.popularity_score,
            "rating": p.rating,
            "review_count": p.review_count
        }
        for p in products
    ]

@router.get("/analytics/revenue/by-product")
def get_revenue_by_product(db: Session = Depends(get_db)):
    orders = db.query(models.Order).all()
    revenue = {}

    for order in orders:
        for item in order.items:
            name = item.get("name", "Unknown")
            if name not in revenue:
                revenue[name] = {"units_sold": 0, "revenue": 0.0}
            revenue[name]["units_sold"] += item.get("quantity", 1)
            revenue[name]["revenue"] += item.get("subtotal", 0.0)

    result = sorted(
        [{"product": k, **v} for k, v in revenue.items()],
        key=lambda x: x["revenue"],
        reverse=True
    )
    return result


@router.get("/analytics/dropoff")
def get_dropoff(db: Session = Depends(get_db)):
    sessions = db.query(models.Session).all()
    pages = ["home", "shop", "product_detail", "cart", "checkout", "order_confirmed", "bounce"]
    counts = {p: 0 for p in pages}
    for s in sessions:
        events = db.query(models.Event).filter(
            models.Event.session_id == s.id
        ).all()
        visited = set()
        for e in events:
            if e.data and e.data.get("page"):
                page = e.data["page"].strip("/").replace("-", "_")
                if page == "": page = "home"
                if page in counts:
                    visited.add(page)
        for p in visited:
            counts[p] += 1
    return counts




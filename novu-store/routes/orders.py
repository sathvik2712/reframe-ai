from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from pydantic import BaseModel
import models
from datetime import datetime

router = APIRouter()

class OrderCreate(BaseModel):
    session_id: str
    name: str
    email: str
    address: str

@router.post("/orders")
def create_order(req: OrderCreate, db: Session = Depends(get_db)):
    cart_items = db.query(models.CartItem).filter(
        models.CartItem.session_id == req.session_id
    ).all()

    if not cart_items:
        raise HTTPException(status_code=400, detail="Cart is empty")

    order_items = []
    total = 0.0

    for item in cart_items:
        product = db.query(models.Product).filter(
            models.Product.id == item.product_id
        ).first()
        if product:
            subtotal = product.price * item.quantity
            total += subtotal
            order_items.append({
                "product_id": product.id,
                "name": product.name,
                "price": product.price,
                "quantity": item.quantity,
                "subtotal": subtotal
            })

    order = models.Order(
        session_id=req.session_id,
        total=round(total, 2),
        items=order_items,
        created_at=datetime.utcnow()
    )
    db.add(order)

    session = db.query(models.Session).filter(
        models.Session.id == req.session_id
    ).first()
    if session:
        session.converted = True
        session.updated_at = datetime.utcnow()

    db.query(models.CartItem).filter(
        models.CartItem.session_id == req.session_id
    ).delete()

    db.commit()
    db.refresh(order)

    return {
        "order_id": order.id,
        "session_id": req.session_id,
        "total": order.total,
        "items": order.items,
        "created_at": order.created_at
    }

@router.get("/orders/{order_id}")
def get_order(order_id: int, db: Session = Depends(get_db)):
    order = db.query(models.Order).filter(
        models.Order.id == order_id
    ).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    return {
        "order_id": order.id,
        "session_id": order.session_id,
        "total": order.total,
        "items": order.items,
        "created_at": order.created_at
    }

@router.get("/orders")
def get_all_orders(db: Session = Depends(get_db)):
    orders = db.query(models.Order).all()
    return [
        {
            "order_id": o.id,
            "session_id": o.session_id,
            "total": o.total,
            "item_count": len(o.items),
            "created_at": o.created_at
        }
        for o in orders
    ]
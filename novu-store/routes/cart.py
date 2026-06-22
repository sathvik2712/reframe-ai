from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from pydantic import BaseModel
import models

router = APIRouter()

class CartAddRequest(BaseModel):
    session_id: str
    product_id: int
    quantity: int = 1

class CartUpdateRequest(BaseModel):
    session_id: str
    product_id: int
    quantity: int

@router.get("/cart/{session_id}")
def get_cart(session_id: str, db: Session = Depends(get_db)):
    items = db.query(models.CartItem).filter(
        models.CartItem.session_id == session_id
    ).all()

    result = []
    total = 0.0
    for item in items:
        product = db.query(models.Product).filter(
            models.Product.id == item.product_id
        ).first()
        if product:
            subtotal = product.price * item.quantity
            total += subtotal
            result.append({
                "cart_item_id": item.id,
                "product_id": product.id,
                "name": product.name,
                "price": product.price,
                "image_url": product.image_url,
                "quantity": item.quantity,
                "subtotal": subtotal
            })

    return {"items": result, "total": round(total, 2), "count": len(result)}

@router.post("/cart")
def add_to_cart(req: CartAddRequest, db: Session = Depends(get_db)):
    existing = db.query(models.CartItem).filter(
        models.CartItem.session_id == req.session_id,
        models.CartItem.product_id == req.product_id
    ).first()

    if existing:
        existing.quantity += req.quantity
        db.commit()
        return {"message": "Quantity updated", "cart_item_id": existing.id}

    item = models.CartItem(
        session_id=req.session_id,
        product_id=req.product_id,
        quantity=req.quantity
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"message": "Added to cart", "cart_item_id": item.id}

@router.put("/cart")
def update_cart(req: CartUpdateRequest, db: Session = Depends(get_db)):
    item = db.query(models.CartItem).filter(
        models.CartItem.session_id == req.session_id,
        models.CartItem.product_id == req.product_id
    ).first()

    if not item:
        raise HTTPException(status_code=404, detail="Cart item not found")

    if req.quantity <= 0:
        db.delete(item)
    else:
        item.quantity = req.quantity
    db.commit()
    return {"message": "Cart updated"}

@router.delete("/cart/{session_id}/{product_id}")
def remove_from_cart(session_id: str, product_id: int, db: Session = Depends(get_db)):
    item = db.query(models.CartItem).filter(
        models.CartItem.session_id == session_id,
        models.CartItem.product_id == product_id
    ).first()

    if not item:
        raise HTTPException(status_code=404, detail="Cart item not found")

    db.delete(item)
    db.commit()
    return {"message": "Item removed"}

@router.delete("/cart/{session_id}")
def clear_cart(session_id: str, db: Session = Depends(get_db)):
    db.query(models.CartItem).filter(
        models.CartItem.session_id == session_id
    ).delete()
    db.commit()
    return {"message": "Cart cleared"}
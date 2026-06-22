from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from database import get_db
import models

router = APIRouter()

@router.get("/products")
def get_products(
    category: str = Query(None),
    min_price: float = Query(None),
    max_price: float = Query(None),
    sort: str = Query(None),
    search: str = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(models.Product)

    if category:
        query = query.filter(models.Product.category == category)
    if min_price is not None:
        query = query.filter(models.Product.price >= min_price)
    if max_price is not None:
        query = query.filter(models.Product.price <= max_price)
    if search:
        query = query.filter(models.Product.name.ilike(f"%{search}%"))

    if sort == "price_asc":
        query = query.order_by(models.Product.price.asc())
    elif sort == "price_desc":
        query = query.order_by(models.Product.price.desc())
    elif sort == "rating":
        query = query.order_by(models.Product.rating.desc())
    elif sort == "popularity":
        query = query.order_by(models.Product.popularity_score.desc())

    products = query.all()
    return [
        {
            "id": p.id,
            "name": p.name,
            "category": p.category,
            "price": p.price,
            "original_price": p.original_price,
            "description": p.description,
            "specs": p.specs,
            "image_url": p.image_url,
            "rating": p.rating,
            "review_count": p.review_count,
            "popularity_score": p.popularity_score,
            "in_stock": p.in_stock
        }
        for p in products
    ]

@router.get("/products/{product_id}")
def get_product(product_id: int, db: Session = Depends(get_db)):
    p = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not p:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Product not found")
    return {
        "id": p.id,
        "name": p.name,
        "category": p.category,
        "price": p.price,
        "original_price": p.original_price,
        "description": p.description,
        "specs": p.specs,
        "image_url": p.image_url,
        "rating": p.rating,
        "review_count": p.review_count,
        "popularity_score": p.popularity_score,
        "in_stock": p.in_stock
    }

@router.get("/products/{product_id}/reviews")
def get_reviews(product_id: int, db: Session = Depends(get_db)):
    reviews = db.query(models.Review).filter(
        models.Review.product_id == product_id
    ).all()
    return [
        {
            "id": r.id,
            "author": r.author,
            "rating": r.rating,
            "title": r.title,
            "body": r.body,
            "date": r.date,
            "verified": r.verified
        }
        for r in reviews
    ]
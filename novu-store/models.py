from sqlalchemy import Column, Integer, String, Float, Boolean, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime

class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    category = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    original_price = Column(Float, nullable=True)
    description = Column(Text)
    specs = Column(JSON)
    image_url = Column(String)
    rating = Column(Float, default=4.0)
    review_count = Column(Integer, default=0)
    popularity_score = Column(Integer, default=0)
    in_stock = Column(Boolean, default=True)
    reviews = relationship("Review", back_populates="product")

class Review(Base):
    __tablename__ = "reviews"
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"))
    author = Column(String)
    rating = Column(Float)
    title = Column(String)
    body = Column(Text)
    date = Column(String)
    verified = Column(Boolean, default=True)
    product = relationship("Product", back_populates="reviews")

class Session(Base):
    __tablename__ = "sessions"
    id = Column(String, primary_key=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)
    persona = Column(String, nullable=True)
    ui_variant = Column(String, nullable=True)
    converted = Column(Boolean, default=False)
    events = relationship("Event", back_populates="session")

class Event(Base):
    __tablename__ = "events"
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, ForeignKey("sessions.id"))
    type = Column(String)
    data = Column(JSON)
    timestamp = Column(DateTime, default=datetime.utcnow)
    session = relationship("Session", back_populates="events")

class CartItem(Base):
    __tablename__ = "cart_items"
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, ForeignKey("sessions.id"))
    product_id = Column(Integer, ForeignKey("products.id"))
    quantity = Column(Integer, default=1)

class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, ForeignKey("sessions.id"))
    total = Column(Float)
    items = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
import models

# Create all tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Novu Store")

# Allow all origins (needed for Reframe SDK later)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Import and include routers
from routes import products, cart, sessions, orders, analytics, pages
from reframe import persona_engine

app.include_router(pages.router)
app.include_router(products.router, prefix="/api")
app.include_router(cart.router, prefix="/api")
app.include_router(sessions.router, prefix="/api")
app.include_router(orders.router, prefix="/api")
app.include_router(analytics.router, prefix="/api")
app.include_router(persona_engine.router, prefix="/api")
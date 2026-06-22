from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

router = APIRouter()
templates = Jinja2Templates(directory="templates")

@router.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(request, "home.html")

@router.get("/shop", response_class=HTMLResponse)
def shop(request: Request):
    return templates.TemplateResponse(request, "shop.html")

@router.get("/product/{product_id}", response_class=HTMLResponse)
def product_detail(request: Request, product_id: int):
    return templates.TemplateResponse(request, "product.html", {"product_id": product_id})

@router.get("/cart", response_class=HTMLResponse)
def cart(request: Request):
    return templates.TemplateResponse(request, "cart.html")

@router.get("/checkout", response_class=HTMLResponse)
def checkout(request: Request):
    return templates.TemplateResponse(request, "checkout.html")

@router.get("/order-confirmed", response_class=HTMLResponse)
def order_confirmed(request: Request):
    return templates.TemplateResponse(request, "order_confirmed.html")
@router.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request):
    return templates.TemplateResponse(request, "dashboard.html")
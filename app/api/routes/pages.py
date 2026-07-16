from fastapi import APIRouter
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi import Request

router = APIRouter()

templates = Jinja2Templates(
    directory="app/templates"
)

@router.get("/")
def login_page(request: Request):

    return templates.TemplateResponse(
        "login.html",
        {"request": request}
    )

@router.get("/admin")
def admin_page(request: Request):

    return templates.TemplateResponse(
        "admin_dashboard.html",
        {"request": request}
    )

@router.get("/enroll")
def enroll_page(request: Request):

    return templates.TemplateResponse(
        "enroll_face.html",
        {"request": request}
    )

@router.get("/webcam-auth")
def webcam_page(request: Request):

    return templates.TemplateResponse(
        "webcam_auth.html",
        {"request": request}
    )

@router.get("/dashboard")
def dashboard_page(request: Request):
    return templates.TemplateResponse(
        "banking_dashboard.html",
        {"request": request}
    )
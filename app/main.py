from fastapi import FastAPI
from fastapi import Request
from fastapi.responses import HTMLResponse
from app.api.routes.auth import router as auth_router
from app.api.routes.recognition import router as recognition_router
from app.api.routes.enroll_face import router as enroll_face_router
from app.api.routes.liveness import router as liveness_router
from app.api.routes.webcam_auth import (
    router as webcam_auth_router
)

from app.api.routes.frame_stream import (
    router as frame_router
)

from app.api.routes.ws_auth import (
    router as ws_auth_router
)

from app.api.routes.pages import (
    router as pages_router
)
from app.api.routes.admin import (
    router as admin_router
)

from app.api.routes.dashboard import (
    router as dashboard_router
)

from app.api.routes.session import (
    router as session_router
)

from app.api.routes.health import (
    router as health_router
)

from app.api.routes.user import (
    router as user_router
)

from fastapi.staticfiles import (
    StaticFiles
)

from fastapi.templating import (
    Jinja2Templates
)
from app.core.schema import init_database

app = FastAPI(
    title="Face Authentication System"
)


@app.on_event("startup")
def startup():
    init_database()

from app.api.routes import banking

app.mount(
    "/static",
    StaticFiles(
        directory="app/static"
    ),
    name="static"
)

templates = (
    Jinja2Templates(
        directory="app/templates"
    )
)

@app.get("/")
def root():

    return {
        "message": "Face Authentication System Running"
    }


@app.get(
    "/login",
    response_class=HTMLResponse
)
def login_page(
    request: Request
):

    return templates.TemplateResponse(
        "login.html",
        {
            "request": request
        }
    )


@app.get(
    "/admin",
    response_class=HTMLResponse
)
def admin_page(
    request: Request
):

    return templates.TemplateResponse(
        "admin_dashboard.html",
        {
            "request": request
        }
    )


@app.get(
    "/enroll",
    response_class=HTMLResponse
)
def enroll_page(
    request: Request
):

    return templates.TemplateResponse(
        "enroll_face.html",
        {
            "request": request
        }
    )


@app.get(
    "/register",
    response_class=HTMLResponse
)
def register_page(
    request: Request
):

    return templates.TemplateResponse(
        "register.html",
        {
            "request": request
        }
    )


@app.get(
    "/webcam-auth",
    response_class=HTMLResponse
)
def webcam_auth_page(
    request: Request
):

    return templates.TemplateResponse(
        "webcam_auth.html",
        {
            "request": request
        }
    )

app.include_router(
    health_router,
    prefix="/api/health",
    tags=["Health"]
)

app.include_router(
    auth_router,
    prefix="/api/auth",
    tags=["Authentication"]
)

app.include_router(
    recognition_router,
    prefix="/api/recognition",
    tags=["Recognition"]
)

app.include_router(
    enroll_face_router,
    prefix="/api/enroll",
    tags=["Enrollment & Recognition"]
)

app.include_router(
    liveness_router,
    prefix="/api/liveness",
    tags=["Liveness"]
)
app.include_router(
    admin_router,
    prefix="/api/admin",
    tags=["Admin"]
)

app.include_router(
    user_router,
    prefix="/api/user",
    tags=["User"]
)


app.include_router(

    session_router,

    prefix="/api/sessions",

    tags=["Sessions"]

)
app.include_router(

    dashboard_router,

    prefix="/api/dashboard",

    tags=["Dashboard"]

)

app.include_router(

    webcam_auth_router,

    prefix="/api/webcam-auth",

    tags=["Webcam Authentication"]
)

app.include_router(
    frame_router,
    prefix="/api/liveness",
    tags=["Frame Stream"]
)

app.include_router(
    pages_router
)

app.include_router(
    ws_auth_router,
    prefix="/api/ws-auth",
    tags=["WebSocket Authentication"]
)
# banking routes started from here 
app.include_router(
    banking.router
)



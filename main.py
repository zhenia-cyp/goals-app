from fastapi import FastAPI, HTTPException
from admin.starlette_auth import admin
from db.mongo_db import users_info
from routers.email import email_router
from routers.goals import goal_router
from routers.health_check import check_health_router
from routers.steps import step_router
from routers.users import user_router
import uvicorn
from core.config import settings
from utils.logger import CustomLogger
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from routers.google_auth import router as google_router
from starlette.middleware.sessions import SessionMiddleware


app = FastAPI()
logger = CustomLogger(
    name=__name__,
    log_file="logs/app_logs.log")

app.add_middleware(
    SessionMiddleware,
    secret_key=settings.SESSION_SECRET_KEY
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://0.0.0.0",
                   "http://frontend",
                   "http://0.0.0.0:80"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)
app.include_router(check_health_router)
app.include_router(user_router)
app.include_router(goal_router)
app.include_router(step_router)
app.include_router(email_router)
app.include_router(google_router)


admin.mount_to(app)

print('Mongo:', list(users_info.find({}, {"_id": 0})))

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
        headers={
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Credentials": "true",
            "Access-Control-Allow-Headers": "Authorization, Content-Type",
            "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE"
        }
    )

if __name__ == "__main__":
    uvicorn.run("main:app", host=settings.HOST, port=settings.PORT, reload=settings.RELOAD)

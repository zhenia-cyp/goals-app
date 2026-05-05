from fastapi import APIRouter
from utils.logger import CustomLogger

check_health_router = APIRouter()

logger = CustomLogger(
    name=__name__,
    log_file="logs/app_logs.log")


@check_health_router.get("/health_check")
def health_check():
    return {'status': 'ok'}



from fastapi import APIRouter, Depends, HTTPException, status
from schemas.schema import EmailSchema
from fastapi.security import OAuth2PasswordBearer
from repositories.users import UserRepository
from services.users import UserService, get_user_repository
from celery_tasks.tasks import email_send
from fastapi.encoders import jsonable_encoder

email_router = APIRouter( prefix="/email",
    tags=["email"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/users/login/")


def get_user_service(repository: UserRepository = Depends(get_user_repository)):
    return UserService(repository)


@email_router.post("/send/")
async def fast_email_send(email_data: EmailSchema,
                          service: UserService = Depends(get_user_service),
                          token: str = Depends(oauth2_scheme)
                          ):
    """sends an email"""
    current_user = service.get_user_by_token(token)
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    task = email_send.delay(
        email_data.to_email, email_data.subject, email_data.body
    )
    return  {"task_id": task.id, 'message': 'Email sent successfully'}


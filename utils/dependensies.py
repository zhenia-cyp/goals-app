from repositories.goals import GoalRepository
from routers.users import get_goal_service
from services.goals import GoalService, get_goal_repository
from services.users import UserService
from routers.users import get_user_service
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def get_user_goals(
    service: UserService = Depends(get_user_service),
    repo: GoalRepository = Depends(get_goal_repository),
    token: str = Depends(oauth2_scheme)
):
    current_user = service.get_user_by_token(token)
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    goals = repo.all(current_user)
    if not goals:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="No goals found")
    return {"detail": "goals exist"}



oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(
    service: UserService = Depends(get_user_service),
    token: str = Depends(oauth2_scheme)
):
    current_user = service.get_user_by_token(token)
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return current_user
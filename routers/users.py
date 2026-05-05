from fastapi import APIRouter, Depends, HTTPException, status, Response, Request
from fastapi.encoders import jsonable_encoder
from repositories.admins import AdminRepository, get_admin_repository
from repositories.goals import GoalRepository
from schemas.schema import RegisterUserSchema, UserResponse, ResetPasswordRequest, ResetPasswordConfirm, ChangePassword, \
    ChangeEmail, VerifyEmail
from schemas.step import GetGoalSchema, GetDaySchema, SelectedDays, ScheduleData, CalendarData
from services.admins import AdminService
from services.collector import CollectorService, get_collector_service
from services.goals import get_goal_repository, GoalService
from services.users import UserService, get_user_repository
from repositories.users import UserRepository
from fastapi.security import OAuth2PasswordBearer
from fastapi.security import OAuth2PasswordRequestForm
from auth.token import create_refresh_token
from auth.token import create_access_token
from auth.token import get_data_from_refresh_token
from celery_tasks.tasks import email_send
from utils.exceptions import TokenExpiredException, CredentialsException
from utils.utils import verify_password, get_hash_password
user_router = APIRouter(
    prefix="/users",
    tags=["users"],
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/users/login/")

def get_admin_service(repository: AdminRepository = Depends(get_admin_repository)):
    return AdminService(repository)

def get_user_service(repository: UserRepository = Depends(get_user_repository)):
    return UserService(repository)

def get_goal_service(repository: GoalRepository = Depends(get_goal_repository)):
    return GoalService(repository)


@user_router.post("/", response_model=UserResponse)
def create(user: RegisterUserSchema,
                  service: UserService = Depends(get_user_service),
                  admin: AdminService = Depends(get_admin_service)):

    """Registers a new user"""
    admin = admin.get_admin_by_username(user.username)
    if admin:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This username already exists"
        )
    new_user = service.create(user)
    if not new_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User already exists"
        )
    verify_token = service.create_verification_token(new_user)
    verify_link = service.create_verification_email_link(verify_token)

    email_subject = "Welcome to our platform!"
    email_body = f"""
            <p>Click the link below to verify your email and activate your account:</p>
            <a href="{verify_link}">Verify Email</a>
            <p>If you did not register, please ignore this email.</p>
        """
    email_send.delay(to_email=new_user.email, subject=email_subject, body=email_body)
    return new_user


@user_router.post("/login/")
def login(response: Response, form_data: OAuth2PasswordRequestForm = Depends(),
          service: UserService = Depends(get_user_service)):
    """authenticates the user and generates a JWT token"""
    current_user = service.get_by_email(email=form_data.username)
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    access_token = service.authenticate_user(form_data.password, current_user)
    new_refresh_token = create_refresh_token({"sub": current_user.email})
    response.set_cookie(
        key="refresh_token",
        value=new_refresh_token,
        httponly=True,
        secure=False,
        samesite="lax",
        max_age= 2 * 24 * 60 * 60
    )
    return {"access_token": access_token, "token_type": "bearer"}


@user_router.post("/refresh/")
def refresh_access_token(request: Request):
    old_refresh_token = request.cookies.get("refresh_token")

    if not old_refresh_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token missing")
    try:
        email = get_data_from_refresh_token(old_refresh_token)
    except TokenExpiredException:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token expired")
    except CredentialsException:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Unexpected error: {str(e)}")

    new_access_token = create_access_token({"sub": email})
    return {"access_token": new_access_token, "token_type": "bearer"}


@user_router.get("/")
def all_users(
         service: UserService = Depends(get_user_service),
         token: str = Depends(oauth2_scheme)):
    """returns all users in database"""
    current_user = service.get_user_by_token(token)
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    users = service.all()
    return users


@user_router.delete("/user_id/")
def all_users(user_id: int,
         service: UserService = Depends(get_user_service),
         token: str = Depends(oauth2_scheme)):
    """returns True if the user is deleted"""
    current_user = service.get_user_by_token(token)
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return service.delete(user_id)


@user_router.post("/logout/")
def logout_user(response: Response, token: str = Depends(oauth2_scheme),
                service: UserService = Depends(get_user_service)):
    """logs out the user by deleting the authentication cookie"""
    current_user = service.get_user_by_token(token)
    if not current_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )
    response.delete_cookie(key="refresh_token")
    return {"message": "successfully logged out"}


@user_router.get("/get/me/")
def get_me(
         service: UserService = Depends(get_user_service),
         token: str = Depends(oauth2_scheme)):
    """this method returns a current_user"""
    current_user = service.get_user_by_token(token)
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    me = service.profile(current_user.id)
    return me


@user_router.post("/password-reset/request/")
async def request_password_reset(
    reset: ResetPasswordRequest,
    service: UserService = Depends(get_user_service),
    ):
    user = service.get_by_email(reset.email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User with this email not found",
        )
    reset_token = service.create_reset_password_token(user)
    reset_link = service.create_reset_link(reset_token)
    email_subject = "Password reset request"
    email_body = f"""
        <h3>Reset your password</h3>
        <p>Click the link below to reset your password:</p>
        <a href="{reset_link}">Reset Password</a>
        <p>If you didn’t request this, please ignore this email.</p>
        """
    email_send.delay(
        to_email=reset.email,
        subject=email_subject,
        body=email_body
    )
    return {"message": "Password reset link has been sent to your email"}


@user_router.post("/reset-password/confirm/")
async def reset_password(reset: ResetPasswordConfirm,
                         service: UserService = Depends(get_user_service)
                         ):
    user = service.reset_password(reset.token, reset.new_password)
    if not user:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to reset password")
    return {"message": "Password successfully reset"}


@user_router.post("/change-password/")
async def change_password(
        psw: ChangePassword,
        service: UserService = Depends(get_user_service),
        token: str = Depends(oauth2_scheme)
          ):
    current_user = service.get_user_by_token(token)
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    if not verify_password(psw.old_password, current_user.hashed_password):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Incorrect old password")

    if psw.old_password == psw.new_password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="New password must be different")

    hashed_new_password = get_hash_password(psw.new_password)
    user = service.update(current_user.id, {"hashed_password": hashed_new_password})
    if not user:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to change password")
    return {"message": "Password changed successfully"}


@user_router.post("/change-email/")
async def change_email(
        email: ChangeEmail,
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
    user = service.get_by_email(str(email.new_email))
    if user is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"This email is already taken."
        )
    old_email = current_user.email
    if current_user.email == email.new_email:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="New email must be different")
    updated_user = service.update(current_user.id, {"email": email.new_email})
    if not updated_user:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update email")
    email_send.delay(
        to_email=old_email,
        subject="Your email has been changed",
        body=f"""
             <p>Hello {current_user.username}, your email was changed to {current_user.email}.</p>
             <p>If you didn't request this, contact support.</p>
             <p>goal service</p>
            """
        )
    return {"message": "Email changed successfully"}


@user_router.post("/verify-email/")
async def verify_email(
        email: VerifyEmail,
        service: UserService = Depends(get_user_service)
         ):
    email = await service.verify_email(email.token)
    if not email:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid verify email token")
    user = service.get_by_email(email)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Email is already verified"
        )
    service.update(user.id, {"is_active": True})
    return {"message": "Email verified successfully. You can now log in."}


@user_router.post("/collect/goal/")
def collect_goal(data: GetGoalSchema,
                  user_service: UserService = Depends(get_user_service),
                  collector_service: CollectorService = Depends(get_collector_service),
                  token: str = Depends(oauth2_scheme),
                  ):
    current_user = user_service.get_user_by_token(token)
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    collector_service.collect_goal(current_user.id, data)
    return {"message": "Goal saved successfully"}


@user_router.post("/collect/day/")
def collect_date(data: GetDaySchema,
                  user_service: UserService = Depends(get_user_service),
                  collector_service: CollectorService = Depends(get_collector_service),
                  token: str = Depends(oauth2_scheme)
                    ):
    current_user = user_service.get_user_by_token(token)
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    document = collector_service.find_one_document(current_user.id)
    collector_service.collect_day(current_user.id, data, document=document)
    return {"message": "Day saved successfully"}


@user_router.post("/collect/week/days/")
def collect_week_days(data: SelectedDays,
                  user_service: UserService = Depends(get_user_service),
                  collector_service: CollectorService = Depends(get_collector_service),
                  token: str = Depends(oauth2_scheme)
                    ):
    current_user = user_service.get_user_by_token(token)
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    document = collector_service.find_one_document(current_user.id)
    collector_service.collect_weekdays(current_user.id, data, document=document)
    return {"message": "WeekDays saved successfully"}


@user_router.get("/saved/data/")
def check_saved_data(
                  user_service: UserService = Depends(get_user_service),
                  collector_service: CollectorService = Depends(get_collector_service),
                  token: str = Depends(oauth2_scheme),
                    ):
    current_user = user_service.get_user_by_token(token)
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    document = collector_service.find_one_document(current_user.id)
    if document:
        if "_id" in document:
            del document["_id"]
        return document
    return {}


@user_router.post("/collect/schedule/")
def check_saved_data(
                  schedule_data: ScheduleData,
                  user_service: UserService = Depends(get_user_service),
                  collector_service: CollectorService = Depends(get_collector_service),
                  token: str = Depends(oauth2_scheme)
                    ):
    current_user = user_service.get_user_by_token(token)
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    for day, time_range in schedule_data.schedule.items():
            if time_range.from_time >= time_range.to_time:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid time range on {day}: from_time must be earlier than to_time."
                )
    schedule = jsonable_encoder(schedule_data.schedule)
    document = collector_service.find_one_document(current_user.id)
    collector_service.update_schedule(current_user.id, schedule,document=document)
    if document:
        if "_id" in document:
            del document["_id"]
        return {"message": "Schedule saved"}
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Document not found",
    )






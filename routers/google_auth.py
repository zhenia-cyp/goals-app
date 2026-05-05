from urllib.parse import urlencode
from starlette.responses import RedirectResponse
from fastapi import APIRouter, Request, status, Response, Depends, HTTPException
from google_auth_oauthlib.flow import Flow
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request as GoogleRequest
from repositories.users import UserRepository, get_user_repository
from schemas.schema import RegisterUserSchema
from services.users import UserService
from auth.token import create_access_token, create_refresh_token
from core.config import settings
from googleapiclient.discovery import build

google_router = APIRouter()

def get_user_service(repository: UserRepository = Depends(get_user_repository)):
    return UserService(repository)

SCOPES = [
    'openid',
    'https://www.googleapis.com/auth/userinfo.email',
    'https://www.googleapis.com/auth/userinfo.profile',
    'https://www.googleapis.com/auth/calendar.events'
]
REDIRECT_URI = "http://localhost:8000/auth/google/callback"

@router.get("/auth/google", response_model=None)
async def login_via_google(request: Request):
    flow = Flow.from_client_config(
        {
            "web": {
                "client_id": settings.GOOGLE_CLIENT_ID,
                "client_secret": settings.GOOGLE_CLIENT_SECRET,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "redirect_uris": [REDIRECT_URI]
            }
        },
        scopes=SCOPES
    )
    flow.redirect_uri = REDIRECT_URI

    authorization_url, state = flow.authorization_url(
        access_type='offline',
        prompt='consent',
        include_granted_scopes='true'
    )
    request.session['state'] = state
    return RedirectResponse(url=authorization_url)

@router.get("/auth/google/callback", response_model=None)
async def google_callback(request: Request):
    state = request.session.get('state')
    code = request.query_params.get('code')
    state_from_google = request.query_params.get('state')
    if not state or state != state_from_google:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid state parameter")
    frontend_url = "http://0.0.0.0/oauth-success"
    redirect_url = f"{frontend_url}?code={code}&state={state}"
    return RedirectResponse(url=redirect_url)

@router.post("/auth/google/finalize/")
async def google_finalize(data: dict,
                          request: Request,
                          response: Response,
                          service: UserService = Depends(get_user_service)):
    code = data.get("code")
    state = data.get("state")
    if not code or not state:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="Invalid code or state")

    flow = Flow.from_client_config(
        {
            "web": {
                "client_id": settings.GOOGLE_CLIENT_ID,
                "client_secret": settings.GOOGLE_CLIENT_SECRET,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "redirect_uris": [REDIRECT_URI]
            }
        },
        scopes=SCOPES,
        state=state
    )
    flow.redirect_uri = REDIRECT_URI

    try:
        flow.fetch_token(code=code)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="Token exchange failed")

    credentials = flow.credentials
    google_access_token = credentials.token
    google_refresh_token = credentials.refresh_token
    user_info_service = build('oauth2', 'v2', credentials=credentials)
    user_info = user_info_service.userinfo().get().execute()
    email = user_info.get('email')
    user = service.get_by_email(email)
    if not user:
        username = service.generate_username()
        profile_info = email.split("@")[0] + '-' + username
        user_data = RegisterUserSchema(
            username=profile_info,
            email=email,
            firstname=profile_info,
            lastname="",
            password=settings.GOOGLE_AUTH_PASSWORD,
            google_access_token=google_access_token,
            google_refresh_token=google_refresh_token,
            is_active=True
        )
        user = service.create(user_data)
    else:
        service.update(user.id, {
            "google_access_token": google_access_token,
            "google_refresh_token": google_refresh_token
        })

    access_token = create_access_token({"sub": user.email})
    refresh_token = create_refresh_token({"sub": user.email})
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=False,
        samesite="lax",
        max_age=2 * 24 * 60 * 60,

    )
    return {"token": access_token}
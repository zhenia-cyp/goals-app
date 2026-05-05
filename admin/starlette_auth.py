from sqlalchemy.exc import SQLAlchemyError
from starlette_admin.contrib.sqlmodel import  Admin, ModelView
from models import User, Goal, Step
from db.database import engine
from starlette.requests import Request
from starlette.responses import Response
from starlette_admin.auth import AdminConfig, AdminUser, AuthProvider
from starlette_admin.exceptions import FormValidationError, LoginFailed
from starlette.middleware import Middleware
from starlette.middleware.sessions import SessionMiddleware
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select
from utils.utils import verify_password
from models.admins import Admin as UserAdmin
from starlette_admin.contrib.sqla import ModelView
from models import Step


Session = sessionmaker(bind=engine)
session = Session()

class UsernameAndPasswordProvider(AuthProvider):

    async def login(
            self,
            username: str,
            password: str,
            remember_me: bool,
            request: Request,
            response: Response,
    ) -> Response:
        if len(username) < 3:
            """Form data validation"""
            raise FormValidationError(
                {"username": "Ensure username has at least 03 characters"}
            )

        stmt = select(UserAdmin).filter_by(username=username)
        result = session.execute(stmt)
        try:
            admin = result.scalar_one()
        except SQLAlchemyError:
            raise LoginFailed("Invalid username or password")

        if admin and verify_password(password, admin.password):
            request.session.update({"username": username})
            return response

        raise LoginFailed("Invalid username or password")


    async def is_authenticated(self, request) -> bool:
        if request.session.get("username", None):
            request.state.user = request.session.get("username")
            return True
        return False


    def get_admin_config(self, request: Request) -> AdminConfig:
        user = request.state.user
        custom_app_title = "Hello, " + user + "!"
        custom_logo_url = None

        return AdminConfig(
            app_title=custom_app_title,
            logo_url=custom_logo_url,
        )


    def get_admin_user(self, request: Request) -> AdminUser:
        user = request.state.user
        photo_url = None
        return AdminUser(username=user)


    async def logout(self, request: Request, response: Response) -> Response:
        request.session.clear()
        return response


admin = Admin(
    engine=engine, title="Administrator Panel",
    auth_provider=UsernameAndPasswordProvider(login_path="/sign-in",
                                              logout_path="/sign-out"),
    middlewares=[Middleware(SessionMiddleware, "a")],
)

admin.add_view(ModelView(User))
admin.add_view(ModelView(Goal))
admin.add_view(ModelView(Step))










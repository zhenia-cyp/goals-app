"""
Асинхронні тести для FastAPI endpoints
Використовує httpx.AsyncClient для тестування HTTP запитів
"""
import pytest
from httpx import AsyncClient
from sqlalchemy.orm import Session
from repositories.users import UserRepository
from services.users import UserService
from schemas.schema import RegisterUserSchema
from auth.token import create_access_token


@pytest.mark.asyncio
async def test_create_user_endpoint(async_client: AsyncClient, test_user_data: dict):
    """Тест створення користувача через API endpoint"""
    response = await async_client.post("/users/", json=test_user_data)
    
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == test_user_data["username"]
    assert data["email"] == test_user_data["email"]
    assert data["is_active"] == test_user_data["is_active"]
    assert "id" in data
    assert "created_at" in data


@pytest.mark.asyncio
async def test_create_duplicate_user(async_client: AsyncClient, test_user_data: dict):
    """Тест створення користувача з дублікатом email"""
    # Створюємо першого користувача
    response1 = await async_client.post("/users/", json=test_user_data)
    assert response1.status_code == 200
    
    # Спробуємо створити того ж користувача знову
    response2 = await async_client.post("/users/", json=test_user_data)
    assert response2.status_code == 409
    assert "already exists" in response2.json()["detail"].lower()


@pytest.mark.asyncio
async def test_login_success(async_client: AsyncClient, session: Session, test_user_data: dict):
    """Тест успішного логіну"""
    # Спочатку створюємо користувача через репозиторій для тесту
    repo = UserRepository(session)
    service = UserService(repo)
    created_user = service.create(RegisterUserSchema(**test_user_data))
    assert created_user is not None
    
    # Активуємо користувача
    repo.update(created_user.id, {"is_active": True})
    
    # Тестуємо логін через API
    login_data = {
        "username": test_user_data["email"],  # OAuth2 використовує email як username
        "password": test_user_data["password"]
    }
    response = await async_client.post(
        "/users/login/",
        data=login_data,  # OAuth2PasswordRequestForm вимагає data, а не json
        headers={"content-type": "application/x-www-form-urlencoded"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert "refresh_token" in response.cookies


@pytest.mark.asyncio
async def test_login_invalid_credentials(async_client: AsyncClient):
    """Тест логіну з невірними обліковими даними"""
    login_data = {
        "username": "nonexistent@example.com",
        "password": "wrongpassword"
    }
    response = await async_client.post(
        "/users/login/",
        data=login_data,
        headers={"content-type": "application/x-www-form-urlencoded"}
    )
    
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_get_all_users_authenticated(async_client: AsyncClient, session: Session, test_user_data: dict):
    """Тест отримання всіх користувачів з авторизацією"""
    # Створюємо користувача
    repo = UserRepository(session)
    service = UserService(repo)
    created_user = service.create(RegisterUserSchema(**test_user_data))
    assert created_user is not None
    
    # Створюємо токен для авторизації
    token = create_access_token({"sub": created_user.email})
    
    # Робимо запит з токеном
    response = await async_client.get(
        "/users/",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    users = response.json()
    assert isinstance(users, list)
    assert len(users) > 0


@pytest.mark.asyncio
async def test_get_all_users_unauthorized(async_client: AsyncClient):
    """Тест отримання користувачів без авторизації"""
    response = await async_client.get("/users/")
    assert response.status_code == 403  # FastAPI повертає 403 для відсутності токена


@pytest.mark.asyncio
async def test_get_me_endpoint(async_client: AsyncClient, session: Session, test_user_data: dict):
    """Тест отримання профілю поточного користувача"""
    # Створюємо користувача
    repo = UserRepository(session)
    service = UserService(repo)
    created_user = service.create(RegisterUserSchema(**test_user_data))
    assert created_user is not None
    
    # Активуємо користувача
    repo.update(created_user.id, {"is_active": True})
    
    # Створюємо токен
    token = create_access_token({"sub": created_user.email})
    
    # Отримуємо профіль
    response = await async_client.get(
        "/users/get/me/",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    profile = response.json()
    assert profile["id"] == created_user.id
    assert profile["email"] == created_user.email
    assert profile["username"] == created_user.username


@pytest.mark.asyncio
async def test_refresh_token(async_client: AsyncClient, session: Session, test_user_data: dict):
    """Тест оновлення access token через refresh token"""
    from auth.token import create_refresh_token
    
    # Створюємо користувача
    repo = UserRepository(session)
    service = UserService(repo)
    created_user = service.create(RegisterUserSchema(**test_user_data))
    assert created_user is not None
    
    # Створюємо refresh token
    refresh_token = create_refresh_token({"sub": created_user.email})
    
    # Робимо запит на оновлення токена
    response = await async_client.post(
        "/users/refresh/",
        cookies={"refresh_token": refresh_token}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_logout(async_client: AsyncClient, session: Session, test_user_data: dict):
    """Тест виходу з системи"""
    # Створюємо користувача
    repo = UserRepository(session)
    service = UserService(repo)
    created_user = service.create(RegisterUserSchema(**test_user_data))
    assert created_user is not None
    
    # Створюємо токен
    token = create_access_token({"sub": created_user.email})
    
    # Вихід
    response = await async_client.post(
        "/users/logout/",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    assert "successfully logged out" in response.json()["message"].lower()


@pytest.mark.asyncio
async def test_password_reset_request(async_client: AsyncClient, session: Session, test_user_data: dict):
    """Тест запиту на скидання пароля"""
    # Створюємо користувача
    repo = UserRepository(session)
    service = UserService(repo)
    created_user = service.create(RegisterUserSchema(**test_user_data))
    assert created_user is not None
    
    # Запитуємо скидання пароля
    response = await async_client.post(
        "/users/password-reset/request/",
        json={"email": test_user_data["email"]}
    )
    
    assert response.status_code == 200
    assert "has been sent" in response.json()["message"].lower()


@pytest.mark.asyncio
async def test_password_reset_request_invalid_email(async_client: AsyncClient):
    """Тест запиту на скидання пароля з неіснуючим email"""
    response = await async_client.post(
        "/users/password-reset/request/",
        json={"email": "nonexistent@example.com"}
    )
    
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_change_password(async_client: AsyncClient, session: Session, test_user_data: dict):
    """Тест зміни пароля"""
    # Створюємо користувача
    repo = UserRepository(session)
    service = UserService(repo)
    created_user = service.create(RegisterUserSchema(**test_user_data))
    assert created_user is not None
    
    # Створюємо токен
    token = create_access_token({"sub": created_user.email})
    
    # Змінюємо пароль
    new_password_data = {
        "old_password": test_user_data["password"],
        "new_password": "NewPassword123!"
    }
    response = await async_client.post(
        "/users/change-password/",
        json=new_password_data,
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    assert "successfully" in response.json()["message"].lower()


@pytest.mark.asyncio
async def test_change_password_wrong_old_password(async_client: AsyncClient, session: Session, test_user_data: dict):
    """Тест зміни пароля з невірним старим паролем"""
    # Створюємо користувача
    repo = UserRepository(session)
    service = UserService(repo)
    created_user = service.create(RegisterUserSchema(**test_user_data))
    assert created_user is not None
    
    # Створюємо токен
    token = create_access_token({"sub": created_user.email})
    
    # Спробуємо змінити пароль з невірним старим паролем
    new_password_data = {
        "old_password": "WrongPassword123!",
        "new_password": "NewPassword123!"
    }
    response = await async_client.post(
        "/users/change-password/",
        json=new_password_data,
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 400
    assert "incorrect" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_delete_user(async_client: AsyncClient, session: Session, test_user_data: dict):
    """Тест видалення користувача"""
    # Створюємо користувача
    repo = UserRepository(session)
    service = UserService(repo)
    created_user = service.create(RegisterUserSchema(**test_user_data))
    assert created_user is not None
    
    # Створюємо токен
    token = create_access_token({"sub": created_user.email})
    
    # Видаляємо користувача
    response = await async_client.delete(
        f"/users/user_id/?user_id={created_user.id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    assert response.json() is True  # Service.delete повертає True при успішному видаленні


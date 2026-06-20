import pytest
from services.user_service import UserService
from models.user import UserCreate
from core.events import EventBus

@pytest.fixture
def svc():
    return UserService(EventBus())

@pytest.mark.asyncio
async def test_create_user(svc):
    data = UserCreate(name="Alice", email="alice@test.com", password="secret")
    user = await svc.create_user(data)
    assert user.name == "Alice"
    assert user.id == 1

@pytest.mark.asyncio
async def test_list_users(svc):
    data = UserCreate(name="Bob", email="bob@test.com", password="secret")
    await svc.create_user(data)
    users = await svc.list_users()
    assert len(users) == 1

@pytest.mark.asyncio
async def test_delete_user(svc):
    data = UserCreate(name="Carol", email="carol@test.com", password="secret")
    user = await svc.create_user(data)
    deleted = await svc.delete_user(user.id)
    assert deleted is True

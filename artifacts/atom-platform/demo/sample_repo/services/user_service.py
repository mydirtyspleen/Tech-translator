from typing import Optional, List
from models.user import User, UserCreate
from core.events import EventBus

class UserService:
    def __init__(self, bus: EventBus):
        self._users: dict = {}
        self._bus = bus
        self._next_id = 1

    async def create_user(self, data: UserCreate) -> User:
        user = User(id=self._next_id, name=data.name, email=data.email)
        self._users[user.id] = user
        self._next_id += 1
        self._bus.emit("user.created", user)
        return user

    async def get_user(self, user_id: int) -> Optional[User]:
        return self._users.get(user_id)

    async def list_users(self) -> List[User]:
        return list(self._users.values())

    async def delete_user(self, user_id: int) -> bool:
        if user_id in self._users:
            del self._users[user_id]
            return True
        return False

from pydantic import BaseModel
from typing import List, Optional
from models.user import User

class Project(BaseModel):
    id: int
    name: str
    owner: User
    collaborators: List[User] = []
    description: Optional[str] = None

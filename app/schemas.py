from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict


class MessageBase(BaseModel):
    sender: str
    content: str
    context: Optional[str] = None

class Message(MessageBase):
    id: int
    session_id: int
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class SessionBase(BaseModel):
    name: str

class SessionCreate(SessionBase):
    pass

class SessionUpdate(BaseModel):
    name: Optional[str] = None
    is_favorite: Optional[bool] = None

class Session(SessionBase):
    id: int
    user_id: str
    is_favorite: bool
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class SessionDetail(Session):
    messages: List[Message]

# app/models.py
from pydantic import BaseModel, validator
from typing import Optional, List
import re

class EmailIn(BaseModel):
    sender: str
    subject: str
    body: str
    message_id: str


class Boat(BaseModel):
    id: str
    name: Optional[str] = None
    type: Optional[str] = None
    price: Optional[float] = None
    color: Optional[str] = None
    size: Optional[str] = None
    location: Optional[str] = None
    link: Optional[str] = None
    description: Optional[str] = None

class OrchestratorResult(BaseModel):
    email_id: str
    intent: str
    boats: List[Boat]
    to_address:str
    reply: str
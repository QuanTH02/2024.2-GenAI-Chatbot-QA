from pydantic import BaseModel
from typing import Union


class QuestionRequest(BaseModel):
    question: str
    conversation_id: Union[int, str]
    user_id: Union[int, str]


class UserID(BaseModel):
    user_id: Union[int, str]


class FileDelete(BaseModel):
    file_name: str
    user_id: Union[int, str] 
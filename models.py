from pydantic import BaseModel
from typing import Optional

class questionResponse(BaseModel):
    question:str
    message:str

class AnswerRequestion(BaseModel):
    answer:str

class AnswerResponse(BaseModel):
    feedback:str
    next_question:str
    score:Optional[int] = None
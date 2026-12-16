from typing import Literal
from datetime import date
from pydantic import BaseModel, Field, ConfigDict
class Entry(BaseModel):
    description: str = Field(min_length=1,max_length=200)
    kind: Literal['receita','despesa','cofrinho','investimento']
    person: str = Field(min_length=1,max_length=100)
    category: str = Field(max_length=100)
    subcategory: str = ""
    payment: str = "Outros"
    necessity: str = 'Não se aplica'
    date: date
    amount: int = Field(ge=0,le=100000000000)
    repeat: Literal['none','monthly','yearly']='none'
    count: int=Field(default=12,ge=1,le=120)
class EntryOut(BaseModel):
    id:int
    description:str
    kind:str
    person:str
    category:str
    subcategory: str = ""
    payment: str = "Outros"
    necessity:str
    date:str
    amount:int
    series:str|None=None

from typing import Literal
from pydantic import BaseModel, Field, ConfigDict
class Entry(BaseModel):
    description: str = Field(min_length=1,max_length=200)
    kind: Literal['receita','despesa','cofrinho','investimento']
    person: str = Field(min_length=1,max_length=100)
    category: str = Field(max_length=100)
    necessity: Literal['Essencial','Importante','Desejo','Não se aplica'] = 'Não se aplica'
    month: str = Field(pattern=r'^\d{4}-(0[1-9]|1[0-2])$')
    planned: int = Field(ge=0,le=100000000000)
    actual: int = Field(ge=0,le=100000000000)
class EntryOut(Entry):
    model_config = ConfigDict(from_attributes=True)
    id: int

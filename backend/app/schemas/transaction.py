from typing import Literal
from datetime import date
from pydantic import BaseModel, Field, ConfigDict, model_validator
class Entry(BaseModel):
    description: str = Field(min_length=1,max_length=200)
    kind: Literal['receita','despesa','cofrinho','investimento','estorno']
    person: str = Field(min_length=1,max_length=100)
    category: str = Field(max_length=100)
    subcategory: str = ""
    payment: str | None = None
    necessity: str = 'Não se aplica'
    date: date
    reference_offset: int = Field(default=0, ge=-120, le=120)
    amount: int = Field(ge=0,le=100000000000)
    card_id: int | None = None
    installments: int = Field(default=1, ge=1, le=120)
    first_installment: int = Field(default=1, ge=1, le=120)
    first_invoice: str | None = Field(default=None, pattern=r'^\d{4}-(0[1-9]|1[0-2])$')
    repeat: Literal['none','monthly','yearly']='none'
    count: int=Field(default=12,ge=1,le=120)
    end_mode: Literal['count','date','never']='count'
    end_date: date | None = None
    @model_validator(mode="after")
    def payment_by_kind(self):
        if self.kind == "estorno":
            self.installments = self.first_installment = 1
            self.repeat = "none"
        if self.kind not in ("despesa", "estorno"):
            self.payment = None
            self.card_id = None
            self.installments = self.first_installment = 1
            self.first_invoice = None
        elif not self.payment:
            self.payment = "Outros"
        return self

class EntryOut(BaseModel):
    id:int
    description:str
    kind:str
    person:str
    category:str
    subcategory: str = ""
    payment: str | None = None
    necessity:str
    date:str
    reference_month:str
    reference_offset:int
    amount:int
    card_id:int|None=None
    installment_group:str|None=None
    installment_number:int|None=None
    installment_count:int|None=None
    purchase_date:str|None=None
    series:str|None=None
    repeat:str='none'
    count:int=12
    end_mode:str='count'
    end_date:str|None=None

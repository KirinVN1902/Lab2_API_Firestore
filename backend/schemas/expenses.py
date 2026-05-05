from pydantic import BaseModel
from typing import Optional
from datetime import datetime

#Lớp nền tảng (cơ sở)
class ExpenseBase(BaseModel):
    title: str          
    amount: float       
    category: str = "Chung"      
    description: Optional[str] = None

#Dữ liệu đầu vào
class ExpenseCreate(ExpenseBase):
    user_id: Optional[str] = None 

#Dữ liệu đầu ra
class ExpenseResponse(ExpenseBase):
    id: str            
    timestamp: datetime
from fastapi import APIRouter, HTTPException, Depends
from schemas.expenses import ExpenseCreate
from services.firebase import db
from dependencies import get_current_user
from datetime import datetime

router = APIRouter(prefix="/expenses", tags=["Expenses"])

@router.post("/")
async def create_expense(expense: ExpenseCreate, user: dict = Depends(get_current_user)):
    try:
        # Tạo một bản ghi mới trong collection 'expenses' trên Firestore
        doc_ref = db.collection("expenses").document()
        expense_data = expense.dict()
        expense_data["user_id"] = user.get("uid") # Lấy UID từ token
        expense_data["timestamp"] = datetime.now()
        
        doc_ref.set(expense_data)
        return {"id": doc_ref.id, "message": "Lưu khoản chi thành công!"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/")
async def get_expenses(user: dict = Depends(get_current_user)):
    try:
        user_id = user.get("uid")
        # Lấy tất cả khoản chi của một người dùng cụ thể
        docs = db.collection("expenses").where("user_id", "==", user_id).stream()
        expenses = []
        for doc in docs:
            data = doc.to_dict()
            data["id"] = doc.id
            expenses.append(data)
        return expenses
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/{expense_id}")
async def delete_expense(expense_id: str, user: dict = Depends(get_current_user)):
    try:
        # Kiểm tra xem khoản chi có tồn tại và thuộc về user này không trước khi xóa
        doc_ref = db.collection("expenses").document(expense_id)
        doc = doc_ref.get()
        
        if not doc.exists:
            raise HTTPException(status_code=404, detail="Không tìm thấy khoản chi")
        
        if doc.to_dict().get("user_id") != user.get("uid"):
            raise HTTPException(status_code=403, detail="Bạn không có quyền xóa khoản chi này")
            
        doc_ref.delete()
        return {"message": "Xóa thành công!"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
from fastapi import Header, HTTPException
from firebase_admin import auth
from services import firebase  # Đảm bảo Firebase được khởi tạo

async def get_current_user(authorization: str = Header(None)):
    
    # Kiểm tra token có hợp lệ không
    # Token hợp lệ phải có Bearer ở đầu
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid token")
    
    id_token = authorization.split("Bearer ")[1]
    
    try:

        # Giải mã token để lấy thông tin người dùng
        decoded_token = auth.verify_id_token(id_token)
        return decoded_token
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Invalid token: {str(e)}")

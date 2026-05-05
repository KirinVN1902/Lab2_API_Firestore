#Khởi tạo kết nối với Firebase
import firebase_admin
from firebase_admin import credentials, firestore, auth
from core.config import settings

if not firebase_admin._apps:
    try:
        # Khởi tạo từ biến môi trường trong file .env
        cred = credentials.Certificate({
            "type": "service_account",
            "project_id": settings.FIREBASE_PROJECT_ID,
            "private_key": settings.FIREBASE_PRIVATE_KEY.replace('\\n', '\n'),
            "client_email": settings.FIREBASE_CLIENT_EMAIL,
            "token_uri": "https://oauth2.googleapis.com/token",
        })
        firebase_admin.initialize_app(cred)
    except Exception as e:
        print(f"Lỗi khởi tạo Firebase từ env: {e}")
        # Thử tìm file JSON nếu biến môi trường lỗi
        import os
        json_path = "api-firebase-e3721-firebase-adminsdk-fbsvc-3506e0a095.json"
        if os.path.exists(json_path):
            cred = credentials.Certificate(json_path)
            firebase_admin.initialize_app(cred)

db = firestore.client() # Đây là đối tượng để thao tác với Database

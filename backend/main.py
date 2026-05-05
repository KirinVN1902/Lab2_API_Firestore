import firebase_admin
from firebase_admin import credentials
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Import cấu hình và các router của bạn
from core.config import settings
from routers import auth, expenses

app = FastAPI(title="API Quản lý chi tiêu")

# 1. Khởi tạo Firebase Admin SDK
if not firebase_admin._apps:
    cred = credentials.Certificate({
        "type": "service_account",
        "project_id": settings.FIREBASE_PROJECT_ID,
        "private_key": settings.FIREBASE_PRIVATE_KEY.replace('\\n', '\n'),
        "client_email": settings.FIREBASE_CLIENT_EMAIL,
        "token_uri": "https://oauth2.googleapis.com/token",
    })
    firebase_admin.initialize_app(cred)

# 2. Cấu hình CORS (Cực kỳ quan trọng để Frontend Streamlit gọi được API)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,  # Cho phép các địa chỉ trong config
    allow_credentials=True,
    allow_methods=["*"],  # Cho phép tất cả các phương thức (GET, POST, PUT, DELETE)
    allow_headers=["*"],  # Cho phép tất cả các headers (bao gồm Authorization)
)

# 3. Kết nối các Endpoints (Mục 4)
app.include_router(auth.router, prefix=settings.API_V1_STR)
app.include_router(expenses.router, prefix=settings.API_V1_STR)

@app.get("/")
async def root():
    return {"message": "Chào mừng đến với app Quản lý Chi tiêu!"}

@app.get("/health")
async def health_check():
    return {"status": "ok"}
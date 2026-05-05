# Dự án Quản lý chi tiêu Cá nhân

Ứng dụng quản lý chi tiêu sử dụng **FastAPI** cho Backend, **Streamlit** cho Frontend và **Firebase** để xác thực & lưu trữ dữ liệu.

---

## 1. Hướng dẫn Cài đặt môi trường

### Yêu cầu hệ thống:
* Python 3.9 trở lên.
* Thiết lập sẵn 1 hệ thống Firebase

### Các bước cài đặt:

1. **Cài đặt thư viện:**
   Trong terminal, chạy lệnh:
   ```bash
   pip install -r requirements.txt
   ```

2. **Cấu hình Backend (`backend/.env`):**
   Tạo file `.env` trong thư mục `backend/` với các thông tin từ Firebase Service Account:
   ```env
   FIREBASE_PROJECT_ID="your-project-id"
   FIREBASE_PRIVATE_KEY="your-private-key"
   FIREBASE_CLIENT_EMAIL="your-client-email"
   ```

3. **Cấu hình Frontend (`frontend/.streamlit/secrets.toml`):**
   Tạo file `secrets.toml` trong thư mục `frontend/.streamlit/` để cấu hình Web API Key và Google Login:
   ```toml
   firebase_web_api_key = "your-web-api-key"

   [google-login]
   google_client_id = "your-google-client-id"
   google_client_secret = "your-google-client-secret"
   google_redirect_uri = "http://localhost:8501/"
   ```

---

## 2. Hướng dẫn chạy Backend


1. Di chuyển vào thư mục backend:
   ```bash
   cd backend
   ```
2. Chạy server:
   ```bash
   uvicorn main:app --reload
   ```
* Server sẽ chạy tại: `http://127.0.0.1:8000`
* Để truy cập vào Swagger UI, có thể truy cập `http://127.0.0.1:8000/docs`

---

## 3. Hướng dẫn chạy Frontend

1. Mở một terminal mới và di chuyển vào thư mục frontend:
   ```bash
   cd frontend
   ```
2. Chạy app:
   ```bash
   streamlit run app.py
   ```
* Lúc này, ứng dụng sẽ mở tại `http://localhost:8501`

---

## 4. Cách sử dụng ứng dụng Quản lý chi tiêu cá nhân

### 4.1 Đăng nhập/Đăng ký

Sử dụng Gmail và mật khẩu để có thể đăng nhập vào hệ thống. Nếu chưa có tài khoản thì có thể đăng ký tài khoản mới bằng cách ấn vào nút Đăng ký. Khi đã đăng ký thành công, để thuận tiện hơn, có thể đăng nhập bằng Google và sử dụng Gmail đã đăng ký.

### 4.2 Quản lý chi tiêu

#### 4.2.1 Thêm chi tiêu

Trong phần Quản lý chi tiêu, có thể thêm chi tiêu bằng cách ấn vào nút "Thêm chi tiêu" và nhập các thông tin chi tiết:
* Thời gian
* Số tiền
* Danh mục
* Ghi chú

#### 4.2.2 Xem chi tiêu
Chi tiêu được hiện ra một cách rõ ràng và cụ thể, dưới dạng bảng. Người dùng có thể xem ngay lập tức.
Người dùng cũng có thể xem thống kê chi tiêu theo tháng, tổng chi tiêu...

#### 4.2.3 Xóa chi tiêu
Người dùng có thể xóa chi tiêu bằng cách ấn vào nút "Xóa" (biểu tượng 🗑️) bên cạnh chi tiêu muốn xóa.

### 4.3 Đăng xuất
Người dùng chọn nút "Đăng xuất" ở góc trên cùng bên trái của màn hình để đăng xuất.


**Các tính năng khác: ** 
* Sẽ cập nhật sau...

## 5. Video demo:
[Link video demo](https://youtu.be/5ItGI__5j6o)


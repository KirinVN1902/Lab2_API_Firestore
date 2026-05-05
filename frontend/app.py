import streamlit as st
import requests
import pandas as pd
import time
from requests_oauthlib import OAuth2Session
import extra_streamlit_components as stx
from datetime import datetime, timedelta

# 1. Cấu hình trang
st.set_page_config(page_title="Quản lý chi tiêu", page_icon="💸", layout="wide")

cookie_manager = stx.CookieManager()

BACKEND_URL = st.secrets.get("backend_url", "http://127.0.0.1:8000/api/v1")

# Lấy API Key Firebase
FIREBASE_WEB_API_KEY = st.secrets.get("firebase_web_api_key", "Chua_cai_dat")

def firebase_auth(email, password, mode="login", full_name=None, avatar_url=None):
    endpoint = "signInWithPassword" if mode == "login" else "signUp"
    url = f"https://identitytoolkit.googleapis.com/v1/accounts:{endpoint}?key={FIREBASE_WEB_API_KEY}"
    try:
        res = requests.post(url, json={"email": email, "password": password, "returnSecureToken": True})
        data = res.json()
        if res.status_code == 200:
            token = data.get("idToken")
            if mode == "signup" and (full_name or avatar_url):
                update_url = f"https://identitytoolkit.googleapis.com/v1/accounts:update?key={FIREBASE_WEB_API_KEY}"
                requests.post(update_url, json={
                    "idToken": token,
                    "displayName": full_name,
                    "photoUrl": avatar_url if avatar_url else f"https://ui-avatars.com/api/?name={full_name}&background=random",
                    "returnSecureToken": True
                })
            return token, None
        return None, data.get("error", {}).get("message", "Lỗi không xác định")
    except Exception as e:
        return None, str(e)

def get_user_info(token):
    url = f"https://identitytoolkit.googleapis.com/v1/accounts:lookup?key={FIREBASE_WEB_API_KEY}"
    try:
        res = requests.post(url, json={"idToken": token})
        if res.status_code == 200:
            return res.json().get("users", [{}])[0]
    except: pass
    return {}

def get_google_auth_url():
    client_id = st.secrets["google-login"]["google_client_id"]
    redirect_uri = st.secrets["google-login"]["google_redirect_uri"]
    scope = ["openid", "https://www.googleapis.com/auth/userinfo.email", "https://www.googleapis.com/auth/userinfo.profile"]
    google = OAuth2Session(client_id, scope=scope, redirect_uri=redirect_uri)
    auth_url, _ = google.authorization_url("https://accounts.google.com/o/oauth2/v2/auth", access_type="offline")
    return auth_url

def get_token_from_google():
    code = st.query_params.get("code")
    if code:
        token_url = "https://oauth2.googleapis.com/token"
        data = {
            "code": code, "client_id": st.secrets["google-login"]["google_client_id"],
            "client_secret": st.secrets["google-login"]["google_client_secret"],
            "redirect_uri": st.secrets["google-login"]["google_redirect_uri"], "grant_type": "authorization_code",
        }
        res = requests.post(token_url, data=data)
        return res.json().get("id_token")
    return None

def exchange_google_token_for_firebase(google_id_token):
    url = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithIdp?key={FIREBASE_WEB_API_KEY}"
    payload = {
        "postBody": f"id_token={google_id_token}&providerId=google.com",
        "requestUri": "http://localhost:8501/",
        "returnIdpCredential": True,
        "returnSecureToken": True
    }
    try:
        res = requests.post(url, json=payload)
        if res.status_code == 200:
            return res.json().get("idToken")
    except: pass
    return None

#2. Quản lý các trạng thái
if "token" not in st.session_state: st.session_state.token = None
if "logout_pressed" not in st.session_state: st.session_state.logout_pressed = False
if "auth_mode" not in st.session_state: st.session_state.auth_mode = "login"
if "user_info" not in st.session_state: st.session_state.user_info = {}

if st.session_state.token is None and not st.session_state.logout_pressed:
    saved_token = cookie_manager.get(cookie="token")
    if saved_token:
        u_info = get_user_info(saved_token)
        if u_info and "localId" in u_info:
            st.session_state.token = saved_token
            st.session_state.user_info = u_info
        else:
            cookie_manager.delete("token")
            st.session_state.token = None

# Google Login
if not st.session_state.token:
    g_token = get_token_from_google()
    if g_token:
        firebase_token = exchange_google_token_for_firebase(g_token)
        if firebase_token:
            st.session_state.token = firebase_token
            st.session_state.user_info = get_user_info(firebase_token)
            cookie_manager.set("token", firebase_token, expires_at=datetime.now() + timedelta(days=7))
            st.query_params.clear()
            st.rerun()
        else:
            st.error("Lỗi: Không thể xác thực Google với Firebase")

#3. Giao diện đăng nhập / Đăng ký
if not st.session_state.token:
    st.title("Quản lý chi tiêu cá nhân 💸")
    if st.session_state.auth_mode == "login":
        st.subheader("Đăng nhập")
        with st.form("login_form"):
            email = st.text_input("Email")
            password = st.text_input("Mật khẩu", type="password")
            remember = st.checkbox("Ghi nhớ đăng nhập", value=True)
            if st.form_submit_button("Đăng nhập", use_container_width=True):
                token, err = firebase_auth(email, password, mode="login")
                if token:
                    st.session_state.token = token
                    st.session_state.user_info = get_user_info(token)
                    st.session_state.logout_pressed = False
                    if remember:
                        cookie_manager.set("token", token, expires_at=datetime.now() + timedelta(days=7))
                    else:
                        cookie_manager.delete("token")
                    time.sleep(1)
                    st.rerun()
                else: st.error(f"Lỗi: {err}")
        st.write("Hoặc")
        st.link_button("Đăng nhập bằng Google", get_google_auth_url(), use_container_width=True)
        if st.button("Chưa có tài khoản? Đăng ký ngay"):
            st.session_state.auth_mode = "register"
            st.rerun()
    else:
        st.subheader("Đăng ký tài khoản mới")
        with st.form("reg_form"):
            full_name = st.text_input("Họ và tên")
            avatar_url = st.text_input("Link ảnh đại diện (không bắt buộc)", placeholder="https://example.com/avatar.jpg")
            email = st.text_input("Email")
            pwd = st.text_input("Mật khẩu (Tối thiểu 6 ký tự)", type="password")
            confirm = st.text_input("Xác nhận mật khẩu", type="password")
            if st.form_submit_button("Đăng ký", use_container_width=True):
                if not full_name: st.error("Vui lòng nhập Họ và tên!")
                elif pwd != confirm: st.error("Mật khẩu không khớp!")
                else:
                    token, err = firebase_auth(email, pwd, mode="signup", full_name=full_name, avatar_url=avatar_url)
                    if token:
                        st.success("Đăng ký thành công! Hãy đăng nhập.")
                        st.session_state.auth_mode = "login"
                        st.rerun()
                    else: st.error(f"Lỗi: {err}")
        if st.button("Đã có tài khoản? Quay lại"):
            st.session_state.auth_mode = "login"
            st.rerun()

#4. Giao diện chính
else:
    user = st.session_state.user_info
    name = user.get("displayName", "Người dùng")
    pic = user.get("photoUrl", "https://www.w3schools.com/howto/img_avatar.png")
    
    st.sidebar.markdown(f"""
        <div style="text-align: center; padding: 10px;">
            <img src="{pic}" style="border-radius: 50%; width: 100px; height: 100px; object-fit: cover; border: 3px solid #000;">
            <h3>Chào, {name}!</h3>
        </div>
    """, unsafe_allow_html=True)
    
    if st.sidebar.button("Đăng xuất", use_container_width=True):
        st.session_state.token = None
        st.session_state.logout_pressed = True
        st.session_state.user_info = {}
        cookie_manager.delete("token")
        st.rerun()

    st.title("Bảng điều khiển chi tiêu 📜")
    
    st.markdown("""
        <style>
        div.stButton > button[kind="primary"] {
            background-color: #000000 !important; color: #ffffff !important;
            border: 2px solid #333333; border-radius: 8px; font-weight: bold;
        }
        [data-testid="stPopover"] button { color: #ff4b4b !important; border: none !important; background: transparent !important; }
        [data-testid="stPopover"] svg { display: none !important; }
        </style>
    """, unsafe_allow_html=True)

    # Thêm khoản chi
    with st.expander("Thêm khoản chi mới"):
        c1, c2 = st.columns(2)
        with c1:
            t = st.text_input("Nội dung")
            a = st.number_input("Số tiền", min_value=0, step=1000)
        with c2:
            cat = st.selectbox("Danh mục", ["Ăn uống", "Di chuyển", "Mua sắm", "Giải trí", "Khác"])
            note = st.text_input("Ghi chú")
        if st.button("Lưu khoản chi", type="primary", use_container_width=True):
            if t and a > 0:
                h = {"Authorization": f"Bearer {st.session_state.token}"}
                if requests.post(f"{BACKEND_URL}/expenses/", json={"title":t, "amount":a, "category":cat, "description":note}, headers=h).status_code == 200:
                    st.success("Đã lưu!")
                    st.rerun()

    # Lấy dữ liệu
    expenses_data = None
    for attempt in range(3):
        h = {"Authorization": f"Bearer {st.session_state.token}"}
        res = requests.get(f"{BACKEND_URL}/expenses/", headers=h)
        if res.status_code == 200:
            expenses_data = res.json()
            break
        elif res.status_code == 401:
            if attempt < 2: time.sleep(1); continue
            else: st.session_state.token = None; cookie_manager.delete("token"); st.rerun()

    if expenses_data is not None:
        if expenses_data:
            df = pd.DataFrame(expenses_data)
            df["amount"] = pd.to_numeric(df["amount"])
            df["timestamp"] = pd.to_datetime(df["timestamp"])
            
            m1, m2 = st.columns(2)
            m1.metric("Tổng chi tiêu", f"{df['amount'].sum():,.0f} đ")
            curr = datetime.now().strftime('%m/%Y')
            df["Tháng"] = df["timestamp"].dt.strftime('%m/%Y')
            m2.metric(f"Tháng {curr}", f"{df[df['Tháng']==curr]['amount'].sum():,.0f} đ")

            df = df.sort_values(by="timestamp", ascending=False)
            df.insert(0, "STT", range(1, len(df) + 1))
            df["Thời gian"] = df["timestamp"].dt.strftime('%d/%m/%Y %H:%M')
            
            st.markdown("---")
            cols = st.columns([0.5, 1.5, 1.2, 1.2, 1.5, 1.8, 0.6])
            lbls = ["STT", "Nội dung", "Số tiền", "Danh mục", "Ghi chú", "Thời gian", "Xóa"]
            for i, l in enumerate(lbls): cols[i].write(f"**{l}**")
            
            for _, row in df.iterrows():
                r = st.columns([0.5, 1.5, 1.2, 1.2, 1.5, 1.8, 0.6])
                r[0].write(f"{row['STT']}")
                r[1].write(row["title"])
                r[2].write(f"{row['amount']:,.0f} đ")
                r[3].write(row["category"])
                r[4].write(row["description"] if row["description"] else "-")
                r[5].write(row["Thời gian"])
                with r[6].popover("🗑️"):
                    st.write("⚠️ **Bạn có chắc chắn muốn xóa khoản chi này không?**")
                    if st.button("Xóa ngay", key=f"d_{row['id']}", type="primary", use_container_width=True):
                        requests.delete(f"{BACKEND_URL}/expenses/{row['id']}/", headers={"Authorization": f"Bearer {st.session_state.token}"})
                        st.rerun()
            
            with st.expander("Xem chi tiết chi tiêu theo tháng"):
                ms = df.groupby("Tháng")["amount"].sum().reset_index()
                ms.columns = ["Tháng", "Tổng chi"]
                ms["Tổng chi"] = ms["Tổng chi"].apply(lambda x: f"{x:,.0f} VNĐ")
                st.dataframe(ms, hide_index=True, use_container_width=True)
        else:
            st.info("Chưa có dữ liệu.")
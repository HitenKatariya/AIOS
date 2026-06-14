import requests

url = "http://127.0.0.1:8000/api/v1/documents/upload"

# Get login token first
login_url = "http://127.0.0.1:8000/api/v1/api/v1/auth/login" # wait, let's check routes.py prefix: APIRouter(prefix="/api/v1")
# The auth login route is @router.post("/auth/login") so it is at http://127.0.0.1:8000/api/v1/auth/login
login_url = "http://127.0.0.1:8000/api/v1/auth/login"

try:
    login_resp = requests.post(login_url, data={"username": "demo", "password": "demo123"})
    print("Login Status:", login_resp.status_code)
    token = login_resp.json().get("access_token")
    print("Token:", token[:15] if token else None)
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Upload test
    files = {"file": ("test.pdf", open("docs/AI OS – Autonomous Personal & Business Operating System.pdf", "rb"), "application/pdf")}
    upload_resp = requests.post(url, headers=headers, files=files)
    print("Upload Status:", upload_resp.status_code)
    print("Upload Response:", upload_resp.text)
except Exception as e:
    print("Error:", e)

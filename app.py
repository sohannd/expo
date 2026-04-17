from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel
import threading
import time
import psutil
import os

app = FastAPI()

USER_EMAIL = "sohan@gmail.com"

# ------------------ STORAGE ------------------
alerts = []

def add_alert(message):
    print(message)
    alerts.append(message)
    if len(alerts) > 20:
        alerts.pop(0)

# ------------------ FAKE BREACH DB ------------------
BREACHED_DATA = [
    {"email": "test@gmail.com", "password": "123456"},
    {"email": "sohan@gmail.com", "password": "password123"},
]

WEAK_PASSWORDS = ["123456", "password", "qwerty", "admin"]

# ------------------ BREACH CHECK ------------------
def check_breach():
    while True:
        for entry in BREACHED_DATA:
            if entry["email"] == USER_EMAIL:
                add_alert("🚨 ALERT: Email found in breach database!")
        time.sleep(10)

# ------------------ NETWORK MONITOR ------------------
def monitor_network():
    while True:
        net = psutil.net_io_counters()
        if net.bytes_sent > 100000000:
            add_alert("⚠️ Unusual network activity detected!")
        time.sleep(5)

# ------------------ FILE SCANNER ------------------
def scan_files():
    while True:
        for root, dirs, files in os.walk("."):
            for file in files:
                if file.endswith(".txt"):
                    try:
                        with open(os.path.join(root, file), "r", errors="ignore") as f:
                            content = f.read()
                            for weak in WEAK_PASSWORDS:
                                if weak in content:
                                    add_alert(f"⚠️ Weak password found in {file}")
                    except:
                        pass
        time.sleep(15)

# ------------------ START THREADS ------------------
@app.on_event("startup")
def start_tasks():
    threading.Thread(target=check_breach, daemon=True).start()
    threading.Thread(target=monitor_network, daemon=True).start()
    threading.Thread(target=scan_files, daemon=True).start()

# ------------------ ROUTES ------------------

# Serve HTML UI
@app.get("/", response_class=HTMLResponse)
def home():
    try:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        file_path = os.path.join(base_dir, "index.html")

        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"<h2>Error loading HTML:</h2><pre>{e}</pre>"

# Send alerts
@app.get("/alerts")
def get_alerts():
    return JSONResponse(content={"alerts": alerts})

# ------------------ CHECK USER DATA ------------------

class CheckRequest(BaseModel):
    email: str
    password: str

@app.post("/check")
def check_user(data: CheckRequest):
    for entry in BREACHED_DATA:
        if entry["email"] == data.email:
            if entry["password"] == data.password:
                return {
                    "status": "breached",
                    "message": "🚨 Email & Password found in breach!"
                }
            return {
                "status": "partial",
                "message": "⚠️ Email found in breach, password may be different"
            }

    return {
        "status": "safe",
        "message": "✅ No breach found"
    }
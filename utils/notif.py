import requests
from datetime import datetime

last_notifs = {}

def alert(message: str):
    WEBHOOK_URL = "<webhook_discord_url>"
    data = {"content": message}
    requests.post(WEBHOOK_URL, json=data)

def send_notif(key: str, text: str, cooldown=900):
    now = datetime.now().timestamp()
    last = last_notifs.get(key)
    if last is None or (now - last) > cooldown:
        alert(text)
        last_notifs[key] = now
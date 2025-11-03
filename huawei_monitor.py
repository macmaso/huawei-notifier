import os
import requests
from datetime import datetime
from fusion_solar_py.client import FusionSolarClient

# ========= CONFIGURACIÓN =========
BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")
HUAWEI_SUBDOMAIN = os.getenv("HUAWEI_SUBDOMAIN")

LOG_FILE = "huawei_log.txt"


def write_log(msg: str):
    """Guarda eventos en un log"""
    with open(LOG_FILE, "a") as f:
        f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")


def send_telegram_message(msg: str):
    """Envía un mensaje por Telegram"""
    if not BOT_TOKEN or not CHAT_ID:
        write_log("❌ BOT_TOKEN o CHAT_ID no definidos.")
        return

    # 🔴 Corregido: sin espacios en la URL
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = {"chat_id": CHAT_ID, "text": msg}
    try:
        r = requests.post(url, data=data, timeout=10)
        if r.status_code != 200:
            write_log(f"⚠️ Error enviando mensaje: {r.text}")
    except Exception as e:
        write_log(f"⚠️ Error enviando mensaje: {e}")


def main():
    write_log("🚀 Iniciando comprobación Huawei...")

    try:
        client =

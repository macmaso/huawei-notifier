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
        client = FusionSolarClient(
            os.getenv("HUAWEI_USER"),
            os.getenv("HUAWEI_PASS"),
            huawei_subdomain=HUAWEI_SUBDOMAIN
        )
        devices = client.get_device_ids()
    except Exception as e:
        msg = f"❌ Error conectando con FusionSolar: {e}"
        write_log(msg)
        send_telegram_message(msg)
        return

    if not devices:
        msg = "⚠️ No se encontraron dispositivos."
        write_log(msg)
        send_telegram_message(msg)
        return

    alertas = []

    for device in devices:
        if "device_id" in device and "type" in device["device_id"] and device["device_id"]["type"].lower() == "inverter":
            device_dn = device["device_id"].get("deviceDn")
            if not device_dn:
                alertas.append(f"⚠️ Inversor sin deviceDn: {device}")
                continue

            try:
                data = client.get_real_time_data(device_dn)
                signals = data.get("data", [])
                grid_current = None

                for group in signals:
                    if "signals" in group:
                        for s in group["signals"]:
                            if s.get("name", "").lower() == "grid current":
                                try:
                                    grid_current = float(s.get("realValue", 0))
                                except (ValueError, TypeError):
                                    grid_current = 0.0

                if grid_current is None:
                    alertas.append(f"⚠️ No se encontró 'Grid current' en {device_dn}")
                elif grid_current <= 0:
                    alertas.append(f"⚠️ Posible pérdida de red ({device_dn}) — corriente = {grid_current} A")
                else:
                    write_log(f"✅ {device_dn}: corriente normal ({grid_current} A).")

            except Exception as e:
                alertas.append(f"⚠️ Error leyendo {device_dn}: {e}")

    # Enviar resumen diario
    if alertas:
        mensaje = "🚨 Alertas del sistema solar Huawei:\n" + "\n".join(alertas)
        send_telegram_message(mensaje)
    else:
        send_telegram_message("✅ Inversores Huawei funcionando correctamente.")

    write_log("🏁 Finalizada comprobación Huawei.")


# --- PRUEBA TEMPORAL: confirmar que Telegram funciona ---
    send_telegram_message("✅ Prueba: el script se ejecutó y Telegram está operativo.")

    write_log("🏁 Finalizada comprobación Huawei.")


if __name__ == "__main__":
    main()

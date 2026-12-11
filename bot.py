import os
import time
import hashlib
import threading
import requests
import feedparser
from bs4 import BeautifulSoup
from flask import Flask

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")

URLS_WEB = [
    "https://rawayana.com",
]

FEEDS_RSS = []

PALABRAS_CLAVE = [
    "caracas", "monumental", "venezuela", "valencia", 
    "entradas", "tickets", "preventa", "58nation", "tour", "2027"
]

hashes_web = {}
links_vistos = set()

app = Flask(__name__)

@app.route("/")
def health_check():
    return "Bot de Rawayana vigilando 24/7", 200

def enviar_alerta(mensaje):
    if not TELEGRAM_TOKEN or not CHAT_ID:
        return
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    try:
        requests.post(url, data={
            "chat_id": CHAT_ID,
            "text": mensaje,
            "parse_mode": "HTML",
            "disable_web_page_preview": False
        }, timeout=10)
    except Exception as e:
        print(f"Error: {e}")

def revisar_webs():
    headers = {"User-Agent": "Mozilla/5.0"}
    for url in URLS_WEB:
        try:
            resp = requests.get(url, headers=headers, timeout=12)
            soup = BeautifulSoup(resp.text, "html.parser")
            for tag in soup(["script", "style"]):
                tag.decompose()
            texto_lower = soup.get_text(" ", strip=True).lower()
            hash_actual = hashlib.md5(texto_lower.encode()).hexdigest()

            if url not in hashes_web:
                hashes_web[url] = hash_actual
            elif hashes_web[url] != hash_actual:
                hashes_web[url] = hash_actual
                encontradas = [p for p in PALABRAS_CLAVE if p in texto_lower]
                extra = f"\n🎯 <b>Palabras clave:</b> {', '.join(encontradas)}" if encontradas else ""
                enviar_alerta(f"🚨 <b>¡CAMBIO DETECTADO EN LA WEB!</b>\n🔗 {url}{extra}")
        except Exception as e:
            print(f"Error revisando {url}: {e}")

def bucle_vigilancia():
    enviar_alerta("🟢 <b>Radar Rawayana encendido.</b>\nVigilando cambios cada 20 segundos...")
    while True:
        revisar_webs()
        time.sleep(20)

if __name__ == "__main__":
    hilo = threading.Thread(target=bucle_vigilancia, daemon=True)
    hilo.start()
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

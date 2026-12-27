import os
import sys
import json
import time
import socket
from datetime import datetime, timezone
import requests
import pika
from flask import Flask, request, jsonify

app = Flask(__name__)

# Mengambil ID unik container untuk membuktikan load balancing nanti
CONTAINER_ID = socket.gethostname()

# Konfigurasi dari Environment Variables (12-Factor App)
VAULT_ADDR = os.getenv("VAULT_ADDR", "http://vault:8200")
VAULT_TOKEN = os.getenv("VAULT_TOKEN", "")
VAULT_SECRET_PATH = os.getenv("VAULT_SECRET_PATH", "secret/data/ecommerce")
RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "rabbitmq")
QUEUE_NAME = os.getenv("RABBITMQ_QUEUE", "antrean_invoice")


def catat_log(level, endpoint, status_code, durasi_ms, pesan, extra=None):
    """Mencetak JSON structured log langsung ke stdout (12-Factor App Faktor 11)."""
    log_entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "level": level,
        "container_id": CONTAINER_ID,
        "endpoint": endpoint,
        "status_code": status_code,
        "latency_ms": round(durasi_ms, 2),
        "message": pesan,
    }
    if extra:
        log_entry.update(extra)
    print(json.dumps(log_entry), file=sys.stdout, flush=True)


def ambil_secret_vault():
    """Mengambil kredensial SMTP / API Payment Gateway dari HashiCorp Vault (read-only)."""
    if not VAULT_TOKEN:
        return None, "VAULT_TOKEN belum diatur di environment variable"

    url = f"{VAULT_ADDR}/v1/{VAULT_SECRET_PATH}"
    headers = {"X-Vault-Token": VAULT_TOKEN}

    try:
        resp = requests.get(url, headers=headers, timeout=3)
        if resp.status_code == 200:
            data = resp.json().get("data", {}).get("data", {})
            return data, None
        return None, f"Gagal membaca Vault (HTTP {resp.status_code})"
    except requests.RequestException as err:
        return None, f"Koneksi ke Vault gagal: {str(err)}"


def kirim_ke_rabbitmq(payload):
    """Mengirim tugas pembuatan PDF invoice & email ke antrean RabbitMQ."""
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host=RABBITMQ_HOST)
    )
    channel = connection.channel()
    channel.queue_declare(queue=QUEUE_NAME, durable=True)
    channel.basic_publish(
        exchange="",
        routing_key=QUEUE_NAME,
        body=json.dumps(payload),
        properties=pika.BasicProperties(delivery_mode=2),
    )
    connection.close()


@app.route("/", methods=["GET"])
def home():
    mulai = time.time()
    durasi = (time.time() - mulai) * 1000
    catat_log("INFO", "/", 200, durasi, "Health check E-Commerce UMKM berhasil")
    return jsonify({
        "layanan": "E-Commerce UMKM Lokal",
        "status": "aktif",
        "dilayani_oleh_container": CONTAINER_ID,
    })


@app.route("/checkout", methods=["POST"])
def checkout():
    mulai = time.time()
    data = request.get_json(silent=True) or {}

    email_pembeli = data.get("email")
    items = data.get("items", [])

    if not email_pembeli or not items:
        durasi = (time.time() - mulai) * 1000
        catat_log("ERROR", "/checkout", 400, durasi, "Payload email atau items kosong")
        return jsonify({"error": "Field 'email' dan 'items' wajib diisi"}), 400

    # 1. Ambil rahasia dari HashiCorp Vault (tanpa hardcoded di kode!)
    secrets, vault_err = ambil_secret_vault()
    if vault_err:
        durasi = (time.time() - mulai) * 1000
        catat_log("ERROR", "/checkout", 500, durasi, vault_err)
        return jsonify({"error": "Gagal mengakses kredensial layanan", "detail": vault_err}), 500

    # Pastikan secret yang dipakai hanya nama/statusnya di log, JANGAN cetak isi password/API key!
    payload_tugas = {
        "email_pembeli": email_pembeli,
        "items": items,
        "smtp_sender": secrets.get("smtp_user", "unknown"),
        "payment_gateway_aktif": bool(secrets.get("payment_api_key")),
        "diproses_oleh": CONTAINER_ID,
    }

    # 2. Kirim tugas ke RabbitMQ untuk diproses asynchronous oleh worker.py (Peran B)
    try:
        kirim_ke_rabbitmq(payload_tugas)
    except Exception as err:
        durasi = (time.time() - mulai) * 1000
        catat_log("ERROR", "/checkout", 503, durasi, f"Gagal kirim ke RabbitMQ: {str(err)}")
        return jsonify({"error": "Antrean sedang tidak tersedia"}), 503

    durasi = (time.time() - mulai) * 1000
    catat_log(
        "INFO",
        "/checkout",
        202,
        durasi,
        "Pesanan diterima dan dikirim ke antrean invoice",
        extra={"email_pembeli": email_pembeli, "jumlah_item": len(items)},
    )
    return jsonify({
        "status": "Pesanan diterima",
        "pesan": "Invoice PDF dan email konfirmasi sedang diproses di latar belakang",
        "dilayani_oleh_container": CONTAINER_ID,
    }), 202


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
    
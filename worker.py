import json
import os
import time
import pika

RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "rabbitmq")
QUEUE_NAME = os.getenv("QUEUE_NAME", "checkout_queue")

def process_order(ch, method, properties, body):
    order = json.loads(body)
    email = order.get("email") or order.get("email_pembeli", "unknown")
    items = order.get("items", [])

    print(f"[WORKER] Menerima pesanan dari {email} | Item: {items}", flush=True)
    # Simulasi generate PDF invoice
    time.sleep(1)
    print(f"[WORKER] PDF invoice berhasil dibuat untuk {email}", flush=True)
    # Simulasi kirim email konfirmasi pesanan
    time.sleep(1)
    print(f"[WORKER] Email konfirmasi pesanan terkirim ke {email}", flush=True)

    ch.basic_ack(delivery_tag=method.delivery_tag)

def main():
    while True:
        try:
            connection = pika.BlockingConnection(
                pika.ConnectionParameters(host=RABBITMQ_HOST)
            )
            channel = connection.channel()
            channel.queue_declare(queue=QUEUE_NAME, durable=True)
            channel.basic_qos(prefetch_count=1)
            channel.basic_consume(queue=QUEUE_NAME, on_message_callback=process_order)

            print(f"[WORKER] Menunggu pesan di antrean '{QUEUE_NAME}'...", flush=True)
            channel.start_consuming()
        except pika.exceptions.AMQPConnectionError:
            print("[WORKER] RabbitMQ belum siap, mencoba ulang dalam 3 detik...", flush=True)
            time.sleep(3)

if __name__ == "__main__":
    main()
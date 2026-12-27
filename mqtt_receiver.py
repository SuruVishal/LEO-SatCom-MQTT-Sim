import csv
import json
import os
import paho.mqtt.client as mqtt

BROKER = "broker.hivemq.com"
PORT = 1883
TOPIC = "suruvishal/leo/telemetry"
CSV_FILE = "wokwi_live_telemetry.csv"

if not os.path.exists(CSV_FILE):
    with open(CSV_FILE, mode="w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["sat", "el", "rng", "fspl", "dopp", "snr", "status", "handover"])

def on_connect(client, userdata, flags, reason_code, properties):
    print(f"Connected to {BROKER}! Listening on topic: {TOPIC}")
    client.subscribe(TOPIC)

def on_message(client, userdata, msg):
    data = json.loads(msg.payload.decode())
    print(
        f"LIVE | {data['sat']} | El:{data['el']:5.1f} | Rng:{data['rng']:6.1f}km | "
        f"Dopp:{data['dopp']:+6.1f}kHz | SNR:{data['snr']:4.1f}dB | "
        f"[{data['status']}] | Handover:{data['handover']}"
    )

    with open(CSV_FILE, mode="a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            data["sat"], data["el"], data["rng"], data["fspl"],
            data["dopp"], data["snr"], data["status"], data["handover"]
        ])

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message
client.connect(BROKER, PORT, 60)
client.loop_forever()
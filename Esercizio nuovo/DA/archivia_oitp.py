import json
import time
import socket
import paho.mqtt.client as mqtt
from cripto import decifra
from archivia import salva

with open("iotp.conf") as f:
    cfg = json.load(f)

last_heartbeat = {}
HEARTBEAT_TIMEOUT = 2 * 2 * 60  # TEMPO_INVIO x coefficiente

udp_log = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
LOG_ADDR = ("127.0.0.1", 11111)

def on_message(client, userdata, msg):
    topic = msg.topic

    if "heartbeat" in topic:
        hb = json.loads(msg.payload.decode())
        last_heartbeat[hb["identita_da"]] = time.time()
        print("Heartbeat:", hb)
        return

    dato = json.loads(decifra(msg.payload.decode()))
    identita = dato["identita_da"]

    if identita not in last_heartbeat or time.time() - last_heartbeat[identita] > HEARTBEAT_TIMEOUT:
        warning = {
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "level": "WARNING",
            "evento": "HEARTBEAT_TIMEOUT",
            "identita_da": identita,
            "codice_nave": "108EX",
            "ultimo_heartbeat": last_heartbeat.get(identita, "N/D"),
            "heartbeat_timeout_min": HEARTBEAT_TIMEOUT // 60,
            "stato": "OFFLINE",
            "azione": "Notifica inviata"
        }

        udp_log.sendto(json.dumps(warning).encode(), LOG_ADDR)
        print("WARNING:", warning)
        return

    print("Dato valido:", dato)
    salva(dato)

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_message = on_message
client.connect(cfg["broker"]["host"], cfg["broker"]["porta"], 60)
client.subscribe(cfg["topic"])
client.subscribe("iotnavi/+/heartbeat")
client.loop_forever()

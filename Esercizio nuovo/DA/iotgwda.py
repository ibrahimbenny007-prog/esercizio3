import socket
import json
import time
import paho.mqtt.client as mqtt
from cripto import cifra

with open("parametri.conf") as f:
    cfg = json.load(f)

HOST = cfg["IP_SERVER"]
PORT = cfg["PORTA_SERVER"]

mqttc = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
mqttc.connect(cfg["BROKER"], cfg["PORTA_BROKER"], 60)
mqttc.loop_start()

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.bind((HOST, PORT))
sock.listen(1)

print("DA in ascolto su", HOST, PORT)

conn, addr = sock.accept()
print("DC collegato:", addr)

buffer_temp = []
buffer_um = []
last_send = time.time()

while True:
    data = conn.recv(4096)
    if not data:
        break

    dato = json.loads(data.decode())
    print("Ricevuto DC:", dato)

    buffer_temp.append(dato["temperatura"])
    buffer_um.append(dato["umidita"])

    if time.time() - last_send >= cfg["TEMPO_INVIO"] * 60:
        tmedia = round(sum(buffer_temp) / len(buffer_temp), cfg["N_DECIMALI"])
        umedia = round(sum(buffer_um) / len(buffer_um), cfg["N_DECIMALI"])

        payload = {
            "cabina": 1,
            "ponte": 1,
            "temperaturam": tmedia,
            "umiditam": umedia,
            "dataeora": time.time(),
            "identita_da": cfg["IDENTITA_DA"],
            "identita_dc": dato["identita_dc"]
        }

        criptato = cifra(json.dumps(payload))
        print("Invio MQTT cifrato:", criptato)

        mqttc.publish(cfg["TOPIC"], criptato)

        heartbeat = {
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "identita_da": cfg["IDENTITA_DA"],
            "codice_nave": "108EX",
            "stato": "ONLINE"
        }

        mqttc.publish(f"iotnavi/{cfg['IDENTITA_DA']}/heartbeat", json.dumps(heartbeat))

        buffer_temp.clear()
        buffer_um.clear()
        last_send = time.time()


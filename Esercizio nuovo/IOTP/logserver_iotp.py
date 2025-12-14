import socket
import json

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("", 11111))

print("Log server UDP attivo sulla porta 11111")

with open("heartbeat.log", "a", encoding="utf-8") as f:
    while True:
        data, addr = sock.recvfrom(4096)
        msg = json.loads(data.decode())
        print("LOG:", msg)
        f.write(json.dumps(msg) + "\n")

#
# Import
#
import json
import os
import sys
import time
import network
import socket
#
# Costanti
#
WIFI_CONFIG = "wifiesp.conf"
DA_CONFIG = "da.conf"
FORMAT = "utf-8"
BUFFER = 1024
SLEEP_TIME = 5
MAX_ATTEMPS = 10
#
# Variabili
#
ssid = None
password = None
ip = None
port = None
wifi = None
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

def wifi_load(path):
    try:
        with open(path, "r", encoding=FORMAT) as f:
            return json.load(f)
    except Exception as e:
        print("File di configurazione non esistente")
        print("Chiusura del programma tra 5 secondi")
        time.sleep(SLEEP_TIME)
        print("Arrivederci")
        sys.exit(1)

def da_load(path):
    try:
        with open(path, "r", encoding=FORMAT) as f:
            return json.load(f)
    except Exception as e:
        print("File di configurazione non esistente")
        print("Chiusura del programma tra 5 secondi")
        time.sleep(SLEEP_TIME)
        print("Arrivederci")
        sys.exit(1)

def connect():
    print("Connessione in corso...")
    global ssid
    global password
    global ip
    global port
    global wifi
    global s
    try:
        wifi_data = wifi_load(WIFI_CONFIG)
        ssid = wifi_data.get("ssid")
        password = wifi_data.get("pw")
        ip_data = da_load(DA_CONFIG)
        ip = ip_data.get("IP")
        port = ip_data.get("porta")
    except Exception as e:
        print("Dati")
    print("ssid:", ssid)
    print("password:", password)
    print("ip:", ip)
    print("port:", port)
    wifi = network.WLAN(network.STA_IF)
    wifi.active(True)
    wifi.connect(ssid, password)
    attempt = 0
    while not wifi.isconnected() and attempt < MAX_ATTEMPS:
        print("Connessione in corso...")
        time.sleep(1)
        attempt += 1
    if wifi.isconnected():
        print("Connesso!")
        print("Indirizzo IP:", wifi.ifconfig()[0])
    else:
        print("Connessione fallita.")
    #
    # Tentativo di connessione con il server
    #
    while True:
        counter = 0
        try:
            s.connect((ip, port))
            print("Connessione TCP al DA stabilita!")
            break
        except Exception as e:
            if counter == 0:
                print("--------------------------------")
                counter += 1
            print("Errore di connessione al server: ", e)
            print("Prossimo tentativo tra 5 secondi")
            if counter == 1:
                print("--------------------------------")
                counter += 1
            time.sleep(SLEEP_TIME)
    data = s.recv(BUFFER).decode(FORMAT)
    return data

def invio(data):
    global s
    if s:
        try:
            s.send(data.encode(FORMAT))
        except Exception as e:
            print(e)
def chiusura():
    s.close()

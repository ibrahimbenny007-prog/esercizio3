# Gestione sensore temperatura e umidità
# DHT11 (celeste) o DHT22 (bianco)
# Raspberry Pico WH
# Utilizzo libreria dht
#
# Script: misurazione_dht.py
#
import time
from machine import Pin
import dht
#
def leggi_temp(N_PIN): 
    #
    sensor = dht.DHT11(Pin(N_PIN))      # Sensore celeste
    #sensor = dht.DHT22(Pin(N_PIN))
    sensor.measure()
    temp = sensor.temperature()
    return temp
#
def leggi_hum(N_PIN):
    sensor = dht.DHT11(Pin(N_PIN))
    sensor.measure()
    hum = sensor.humidity()
    return hum
#
def pin_segnale():
    pin = 0   # Oppure lettura da un file di configurazione
    return pin
#
# enneci - ottobre 2024
# laboratorio LTR - IIS Euganeo - Este (PD)
# enneci www.enneci.cloud
# Licenza CC BY-NC
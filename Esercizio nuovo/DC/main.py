#
# Imports
#
import json
import time
import sys
import misurazione_dht # Modulo fornito dal Enneci.Cloud
import wifiesp # 1
#
# Costanti
#
FILE_CONFIG = "configurazione.conf"
FORMAT = "utf-8"
BUFFER = 1024
SLEEP_TIME = 5
#
# Recupera il file di configurazione
#
def config_load(path):
    print("Recupero dati")
    try:
        with open(path, "r") as f:
            return json.load(f)
    except Exception as e:
        print(e)
        print("File di configurazione non esistente")
        print("Chiusura del programma tra 5 secondi")
        time.sleep(SLEEP_TIME)
        print("Arrivederci")
        sys.exit(1)

#
# Main
#
def main():
    try:
        print("Inizio programma")
        #
        # Variabili dal file di configurazione
        #
        file_config = config_load(FILE_CONFIG)
        print("Dati recuperati")
        IDENTITY_DC = file_config.get("identita_dc")
        CABIN = file_config.get("cabina")
        BRIDGE = file_config.get("ponte")
        SENSOR = file_config.get("sensore")
        cablaggio = file_config.get("cablaggio")
        PIN = cablaggio.get("segnale")
        print(PIN)

        #
        # Variabili
        #
        readings = 0

        #
        # Dopo aver completato la connessione con il server aspetta di ricevere dal Server: 1. TEMPO_RILEVAZIONE 2. N_DECIMALI
        #
        try:
            data = wifiesp.connect()
            #
            # Controllo che data abbia effettivamente dei dati
            #
            if data:
                try:
                    message = json.loads(data)
                    INTERVAL = int(message.get("TEMPO_RILEVAZIONE"))
                    N_DECIMAL = int(message.get("N_DECIMALI"))
                except Exception as e:
                    print("-----------------------------------------")
                    print("Intervarllo non specificato, autoset a 10")
                    INTERVAL = 10
                    print("Decimali non specificati, autoset a 2")
                    print("-----------------------------------------")
                    N_DECIMAL = 2
            else:
                print("Dati ricevuti da iotgwda inesistenti perfavore ricontrollare [parametri.conf]")
                sys.exit(1)
        except Exception as e:
            print("Errore di trasferimento dati")
            sys.exit(1)
        #
        # Mostra l'intervallo impostato
        #
        print("--------------------------------")
        print(f"Intervallo impostato a {INTERVAL} secondi")
        #
        # Mostra i decimali impostati
        #
        print(f"Decimali impostati a {N_DECIMAL} decimali")
        print("--------------------------------")

        #
        # Creazione del pacchetto ed invio dei dati al Server
        #
        try:
            while True:
                readings += 1
                temp = misurazione_dht.leggi_temp(PIN)
                um = misurazione_dht.leggi_hum(PIN)
                time_print = time.time()

                #
                # Creazione payload
                #
                p = {
                    "cabina": CABIN,
                    "ponte": BRIDGE,
                    "sensore": SENSOR,
                    "identita_dc": IDENTITY_DC,
                    "osservazione": {
                        "rilevazione": readings,
                        "temperatura": round(float(temp), N_DECIMAL),
                        "umidita": round(float(um), N_DECIMAL),
                        "dataeora": time_print
                    }
                }
                print("Dati pronti ad essere inviati")
                j = json.dumps(p)
                wifiesp.invio(j)
                print(f"Dati inviati al DA: \n N_Letture: {readings} \n Temp: {temp} \n Um: {um}")
                print("-------------------")
                time.sleep(INTERVAL)
        except Exception as e:
            print("Errore di trasferimento dati",e)
            wifiesp.chiusura()
    except Exception as e:
        wifiesp.chiusura()
        print(e)

main()

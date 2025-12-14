import json

def salva(dato):
    with open("iotdata.dbt", "a", encoding="utf-8") as f:
        f.write(json.dumps(dato) + "\n")

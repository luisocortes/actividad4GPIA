import pandas as pd
from pathlib import Path

positivos = [
    "La terminal funciona perfectamente", "Recibí mis depósitos a tiempo",
    "Excelente servicio de atención", "Las comisiones son razonables",
    "La instalación fue muy sencilla", "Los pagos se procesan rápidamente",
    "Me resolvieron el problema enseguida", "Estoy satisfecho con el servicio",
    "La aplicación es muy fácil de usar", "Nunca he tenido problemas con los cobros"
]
negativos = [
    "La terminal falla constantemente", "No he recibido mis depósitos",
    "El servicio de atención es pésimo", "Las comisiones son demasiado altas",
    "La instalación fue complicada", "Los pagos tardan demasiado",
    "Nadie ha resuelto mi problema", "Estoy decepcionado con el servicio",
    "La aplicación presenta muchos errores", "He perdido ventas por fallas en la terminal"
]
neutrales = [
    "Tengo una terminal en mi negocio", "Los depósitos se realizan diariamente",
    "El servicio cuenta con atención telefónica", "Las comisiones dependen del contrato",
    "La terminal fue instalada el lunes", "Los pagos se registran en el sistema",
    "Tengo una solicitud de aclaración", "Utilizo el servicio desde hace seis meses",
    "La aplicación muestra las transacciones", "Mi negocio acepta pagos con tarjeta"
]
contextos = ["", " En mi comercio.", " Durante la operación de mi negocio."]
registros = []
for sentimiento, comentarios in [("positivo", positivos), ("negativo", negativos), ("neutral", neutrales)]:
    for comentario in comentarios:
        for contexto in contextos:
            registros.append({"texto": comentario + contexto, "sentimiento": sentimiento})

df = pd.DataFrame(registros).sample(frac=1, random_state=42).reset_index(drop=True)
Path("data").mkdir(exist_ok=True)
df.to_csv("data/dataset.csv", index=False, encoding="utf-8-sig")
print(df["sentimiento"].value_counts())
print("Total:", len(df))

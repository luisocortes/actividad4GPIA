import gc, time
import pandas as pd
import torch
from transformers import pipeline
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

MODELOS = {
    "RoBERTuito": ("pysentimiento/robertuito-sentiment-analysis", "a2cc0f67ebd705c55191e25a05ba23d885fcc09b"),
    "XLM-RoBERTa": ("cardiffnlp/twitter-xlm-roberta-base-sentiment", "f2f1202b1bde07342385c3f807f9c07cd8f5cf8"),
    "BERT Multilingual": ("nlptown/bert-base-multilingual-uncased-sentiment", "8f6f4e3a8f70be4b65d3a4a8762b67d81cda240d"),
}
ETIQUETAS = {"POS":"positivo", "NEG":"negativo", "NEU":"neutral", "positive":"positivo",
             "negative":"negativo", "neutral":"neutral", "1 star":"negativo",
             "2 stars":"negativo", "3 stars":"neutral", "4 stars":"positivo", "5 stars":"positivo"}

def normalizar(etiqueta, nombre):
    if etiqueta in ETIQUETAS: return ETIQUETAS[etiqueta]
    # Algunas versiones de Transformers exponen las etiquetas genéricas LABEL_n.
    if etiqueta.startswith("LABEL_"):
        indice = int(etiqueta.split("_")[-1])
        orden = {"RoBERTuito": ["negativo", "neutral", "positivo"],
                 "XLM-RoBERTa": ["negativo", "neutral", "positivo"]}
        if nombre in orden and indice < len(orden[nombre]): return orden[nombre][indice]
    raise ValueError(f"Etiqueta no contemplada para {nombre}: {etiqueta}")

df = pd.read_csv("data/dataset.csv")
resultados, predicciones = [], df.copy()
for nombre, (ruta, revision) in MODELOS.items():
    clasificador = pipeline("sentiment-analysis", model=ruta, revision=revision, device=0)
    n_parametros = sum(p.numel() for p in clasificador.model.parameters())
    clasificador("El servicio funciona bien", truncation=True)
    etiquetas, tiempos, confianzas = [], [], []
    torch.cuda.reset_peak_memory_stats()
    for texto in df["texto"]:
        torch.cuda.synchronize(); inicio = time.perf_counter()
        salida = clasificador(texto, truncation=True)[0]
        torch.cuda.synchronize(); tiempos.append((time.perf_counter()-inicio)*1000)
        etiquetas.append(normalizar(salida["label"], nombre)); confianzas.append(salida["score"])
    reales = df["sentimiento"]
    predicciones[nombre] = etiquetas
    predicciones[nombre + "_confianza"] = confianzas
    resultados.append({"Modelo":nombre, "Accuracy":accuracy_score(reales, etiquetas),
        "Precision":precision_score(reales, etiquetas, average="macro", zero_division=0),
        "Recall":recall_score(reales, etiquetas, average="macro", zero_division=0),
        "F1-score":f1_score(reales, etiquetas, average="macro", zero_division=0),
        "Latencia (ms)":sum(tiempos)/len(tiempos), "Parametros (M)":n_parametros/1e6,
        "Memoria GPU (MB)":torch.cuda.max_memory_allocated()/1024**2, "Revision":revision})
    del clasificador; gc.collect(); torch.cuda.empty_cache()

from pathlib import Path
Path("results").mkdir(exist_ok=True)
pd.DataFrame(resultados).to_csv("results/metricas_recalculadas.csv", index=False)
predicciones.to_csv("results/predicciones.csv", index=False, encoding="utf-8-sig")
print(pd.DataFrame(resultados).round(4).to_string(index=False))

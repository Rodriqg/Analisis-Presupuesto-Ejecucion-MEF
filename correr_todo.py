"""Corre todo el pipeline en orden: Bronze → Silver → Gold. Usar con el Python del entorno:

    .venv/bin/python correr_todo.py               todo, desde la descarga
    .venv/bin/python correr_todo.py --desde 06a   continúa desde ese notebook

Se detiene en el primer error. Los notebooks no se modifican: sus salidas no se guardan.
"""

import argparse
import time
from pathlib import Path

import nbformat
from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError

RAIZ = Path(__file__).resolve().parent
ORDEN = [
    "bronze/01_bronze_descarga",        # descarga SIAF, SISMEPRE y RENAMU (unos 7 GB)
    "bronze/01b_bronze_manual",         # registra los PDF de clasificación del MEF (vienen en git)
    "silver/03b_silver_siaf",
    "silver/04b_silver_sismepre",
    "silver/04c_silver_clasificacion",
    "silver/05b_silver_renamu",
    "gold/06a_gold_modelo",
    "gold/07_gold_kpis",
    "gold/06b_gold_auditoria",          # al final: audita a todos los anteriores
]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--desde", default="01", help="inicio del nombre del notebook, p. ej. 06a")
    desde = ap.parse_args().desde
    nombres = [Path(n).name for n in ORDEN]
    inicio = next((i for i, n in enumerate(nombres) if n.startswith(desde)), None)
    if inicio is None:
        print(f"No hay ningún notebook que empiece con '{desde}'. Opciones: {', '.join(nombres)}")
        return 2

    t0 = time.time()
    for i, n in enumerate(ORDEN[inicio:], inicio + 1):
        ruta = RAIZ / "data" / f"{n}.ipynb"
        print(f"[{i}/{len(ORDEN)}] {n} ...", end=" ", flush=True)
        t = time.time()
        nb = nbformat.read(ruta, as_version=4)
        try:
            NotebookClient(nb, timeout=None, kernel_name="python3", resources={"metadata": {"path": str(ruta.parent)}}).execute()
        except CellExecutionError as e:
            print(f"ERROR\n\n{e}\n\nPara continuar desde aquí: correr_todo.py --desde {ruta.name.split('_')[0]}")
            return 1
        print(f"listo en {(time.time() - t) / 60:.1f} min", flush=True)
    print(f"\nTodo listo en {(time.time() - t0) / 60:.1f} min. Para ver los dashboards:\n"
          "  cd consumo/streamlit\n  ../../.venv/bin/streamlit run app.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

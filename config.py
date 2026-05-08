import json
from pathlib import Path

# ─── API ──────────────────────────────────────────────────────────────────────
CLAVE_TMDB   = "bbebbdaa8cd31860fec243bc13410d56"
CLAVE_GROQ   = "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"
TMDB_BASE    = "https://api.themoviedb.org/3"
RUTA_IMAGEN  = "https://image.tmdb.org/t/p/w185"

# ─── ESTILOS ──────────────────────────────────────────────────────────────────
DARK_BG      = "#0a0a0f"
CARD_BG      = "#141420"
CARD_BORDER  = "#2a2535"
GOLD         = "#c9a84c"
TEXT_PRIMARY = "#f0ece3"
TEXT_MUTED   = "#8a8070"
TEXT_DIM     = "#5a5248"
GREEN_YES    = "#4dca82"
RED_NO       = "#ca4d4d"

ESTILO_BASE = f"""
QMainWindow, QWidget#root {{
    background-color: {DARK_BG};
}}
QScrollArea {{
    background-color: transparent;
    border: none;
}}
QScrollBar:vertical {{
    background: {CARD_BG};
    width: 6px;
    border-radius: 3px;
}}
QScrollBar::handle:vertical {{
    background: {CARD_BORDER};
    border-radius: 3px;
    min-height: 20px;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}
"""

# ─── DATOS DEL ÁRBOL ──────────────────────────────────────────────────────────
def cargar_datos_arbol() -> dict:
    path = Path(__file__).parent / "tree_data.json"
    with open(path, encoding="utf-8") as f:
        raw = json.load(f)

    # Convertir claves de string a int donde corresponde
    data = {
        "genres":           raw["genres"],
        "tree_questions":   {int(k): v for k, v in raw["tree_questions"].items()},
        "question_profiles":{int(k): v for k, v in raw["question_profiles"].items()},
        "base_params":      {int(k): v for k, v in raw["base_params"].items()},
    }
    return data


DATOS_ARBOL = cargar_datos_arbol()
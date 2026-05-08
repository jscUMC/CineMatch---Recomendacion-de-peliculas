"""
SRP: cada clase gestiona exclusivamente su propia pantalla.
Las pantallas no conocen la lógica de negocio; se comunican sólo con señales.
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QFrame, QGridLayout,
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont, QPixmap

from config import (
    DARK_BG, CARD_BG, CARD_BORDER, GOLD,
    TEXT_PRIMARY, TEXT_MUTED, TEXT_DIM,
    GREEN_YES, RED_NO, DATOS_ARBOL,
)

GENRES = DATOS_ARBOL["genres"]


# ─── Helpers de UI (sin estado, funciones puras) ──────────────────────────────

def make_label(text, size=14, color=TEXT_PRIMARY, bold=False, family=""):
    lbl = QLabel(text)
    f   = QFont(family or "Georgia", size)
    f.setBold(bold)
    lbl.setFont(f)
    lbl.setStyleSheet(f"color: {color}; background: transparent;")
    lbl.setWordWrap(True)
    return lbl


def make_card_frame() -> QFrame:
    f = QFrame()
    f.setStyleSheet(f"""
        QFrame {{
            background-color: {CARD_BG};
            border: 1px solid {CARD_BORDER};
            border-radius: 14px;
        }}
    """)
    return f


# ─── Pantallas ────────────────────────────────────────────────────────────────

class GenreScreen(QWidget):
    genre_selected = pyqtSignal(dict)

    def __init__(self):
        super().__init__()
        self.setObjectName("root")
        self._build()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(32, 32, 32, 32)
        root.setSpacing(8)

        logo = make_label("◆ CineMatch", 11, GOLD)
        logo.setStyleSheet(f"color:{GOLD}; letter-spacing:4px; background:transparent;")
        root.addWidget(logo)

        title = make_label("¿Qué tipo\nde película?", 32, TEXT_PRIMARY, bold=True, family="Georgia")
        title.setStyleSheet(f"color:{TEXT_PRIMARY}; background:transparent;")
        root.addWidget(title)

        root.addWidget(make_label("Selecciona tu género favorito para comenzar", 13, TEXT_MUTED))
        root.addSpacing(16)

        sec = make_label("GÉNEROS", 10, GOLD)
        sec.setStyleSheet(f"color:{GOLD}; letter-spacing:3px; background:transparent;")
        root.addWidget(sec)
        root.addSpacing(8)

        grid = QGridLayout()
        grid.setSpacing(10)
        for i, g in enumerate(GENRES):
            grid.addWidget(self._genre_btn(g), i // 4, i % 4)
        root.addLayout(grid)
        root.addStretch()

    def _genre_btn(self, g: dict) -> QPushButton:
        btn = QPushButton(f"{g['icon']}\n{g['name']}")
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setMinimumHeight(80)
        btn.setFont(QFont("DM Sans", 12))
        btn.setStyleSheet(f"""
            QPushButton {{
                background: {CARD_BG};
                color: {TEXT_MUTED};
                border: 1px solid {CARD_BORDER};
                border-radius: 10px;
                padding: 12px;
            }}
            QPushButton:hover {{
                border-color: {GOLD};
                color: {TEXT_PRIMARY};
                background: #1e1a2a;
            }}
        """)
        btn.clicked.connect(lambda _, genre=g: self.genre_selected.emit(genre))
        return btn


class QuestionScreen(QWidget):
    answered = pyqtSignal(bool)

    def __init__(self):
        super().__init__()
        self.setObjectName("root")
        self._build()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(32, 32, 32, 32)
        root.setSpacing(10)

        self.logo = make_label("◆ CineMatch", 11, GOLD)
        self.logo.setStyleSheet(f"color:{GOLD}; letter-spacing:4px; background:transparent;")
        root.addWidget(self.logo)

        self.genre_tag = make_label("", 11, GOLD)
        self.genre_tag.setStyleSheet(
            f"color:{GOLD}; background:#1e1a0a; border:1px solid #c9a84c44; "
            f"border-radius:20px; padding:3px 10px; letter-spacing:1px;"
        )
        root.addWidget(self.genre_tag)
        root.addSpacing(4)

        self.progress_label = make_label("Pregunta 1", 11, TEXT_DIM)
        root.addWidget(self.progress_label)

        # Barra de progreso
        self.progress_bar_bg = QFrame()
        self.progress_bar_bg.setFixedHeight(4)
        self.progress_bar_bg.setStyleSheet(f"background:{CARD_BG}; border-radius:2px; border:none;")
        pb_layout = QHBoxLayout(self.progress_bar_bg)
        pb_layout.setContentsMargins(0, 0, 0, 0)
        self.progress_fill = QFrame()
        self.progress_fill.setFixedHeight(4)
        self.progress_fill.setStyleSheet(f"background:{GOLD}; border-radius:2px; border:none;")
        pb_layout.addWidget(self.progress_fill)
        pb_layout.addStretch()
        root.addWidget(self.progress_bar_bg)

        self.dots_layout = QHBoxLayout()
        self.dots_layout.setSpacing(6)
        self.dots_layout.addStretch()
        root.addLayout(self.dots_layout)
        root.addSpacing(8)

        self.ai_badge = make_label("  🤖  Preguntas generadas por IA", 11, "#378ADD")
        self.ai_badge.setStyleSheet(
            "color:#378ADD; background:#0d1a2e; border:1px solid #185FA544; "
            "border-radius:20px; padding:4px 10px; letter-spacing:1px;"
        )
        self.ai_badge.hide()
        root.addWidget(self.ai_badge)

        # Tarjeta de pregunta
        card = make_card_frame()
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(24, 24, 24, 24)
        card_layout.setSpacing(20)

        self.question_lbl = make_label("", 20, TEXT_PRIMARY, family="Georgia")
        self.question_lbl.setAlignment(Qt.AlignmentFlag.AlignLeft)
        card_layout.addWidget(self.question_lbl)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)
        btn_row.addWidget(self._answer_btn("✓  Sí", GREEN_YES, "#2a7a4a", "#0d2e1d", "#0a2018", True))
        btn_row.addWidget(self._answer_btn("✗  No", RED_NO,   "#7a2a2a", "#2e0d0d", "#200909", False))
        card_layout.addLayout(btn_row)

        root.addWidget(card)
        root.addStretch()

    def _answer_btn(self, text, color, border, hover_bg, press_bg, value: bool) -> QPushButton:
        btn = QPushButton(text)
        btn.setMinimumHeight(48)
        btn.setFont(QFont("DM Sans", 14, QFont.Weight.Medium))
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {color};
                border: 1px solid {border};
                border-radius: 10px;
            }}
            QPushButton:hover   {{ background: {hover_bg}; }}
            QPushButton:pressed {{ background: {press_bg}; }}
        """)
        btn.clicked.connect(lambda: self.answered.emit(value))
        if text.startswith("✓"):
            self.btn_yes = btn
        else:
            self.btn_no = btn
        return btn

    def set_question(self, text: str, current: int, total: int, answers: list, is_ai: bool):
        self.question_lbl.setText(text)
        self.progress_label.setText(f"Pregunta {current} de {total}")
        pct = (current - 1) / max(total, 1)
        self.progress_fill.setFixedWidth(int(pct * 500))
        self.ai_badge.setVisible(is_ai)
        self._refresh_dots(answers)

    def set_genre(self, genre: dict):
        self.genre_tag.setText(f"{genre['icon']}  {genre['name']}")

    def _refresh_dots(self, answers: list):
        while self.dots_layout.count() > 1:
            item = self.dots_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        for a in answers:
            dot = QFrame()
            dot.setFixedSize(8, 8)
            dot.setStyleSheet(
                f"background:{GREEN_YES if a else RED_NO}; border-radius:4px; border:none;"
            )
            self.dots_layout.insertWidget(self.dots_layout.count() - 1, dot)


class LoadingScreen(QWidget):
    _FRAMES = ["🎬", "🎞️", "🎥", "📽️"]

    def __init__(self):
        super().__init__()
        self.setObjectName("root")
        self._fi = 0

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(20)

        self.icon_lbl = make_label("🎬", 56)
        self.icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.icon_lbl)

        self.msg_lbl = make_label("Analizando tus preferencias...", 18, TEXT_MUTED, family="Georgia")
        self.msg_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.msg_lbl)

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(600)

    def _tick(self):
        self._fi = (self._fi + 1) % len(self._FRAMES)
        self.icon_lbl.setText(self._FRAMES[self._fi])

    def set_message(self, msg: str):
        self.msg_lbl.setText(msg)


class ResultsScreen(QWidget):
    restart_clicked = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.setObjectName("root")
        self._img_workers    = []
        self._poster_labels  = {}
        self._build()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(32, 32, 32, 32)
        root.setSpacing(8)

        logo = make_label("◆ CineMatch", 11, GOLD)
        logo.setStyleSheet(f"color:{GOLD}; letter-spacing:4px; background:transparent;")
        root.addWidget(logo)

        self.title_lbl = make_label("Tu selección", 26, TEXT_PRIMARY, bold=True, family="Georgia")
        root.addWidget(self.title_lbl)

        self.sub_lbl = make_label("", 13, TEXT_MUTED)
        root.addWidget(self.sub_lbl)
        root.addSpacing(12)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet("background:transparent; border:none;")

        self.movies_widget = QWidget()
        self.movies_widget.setStyleSheet("background:transparent;")
        self.movies_layout = QVBoxLayout(self.movies_widget)
        self.movies_layout.setSpacing(12)
        self.movies_layout.setContentsMargins(0, 0, 0, 0)
        scroll.setWidget(self.movies_widget)
        root.addWidget(scroll, 1)

        restart_btn = QPushButton("↺  Empezar de nuevo")
        restart_btn.setFont(QFont("DM Sans", 12))
        restart_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        restart_btn.setFixedHeight(40)
        restart_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {TEXT_MUTED};
                border: 1px solid {CARD_BORDER};
                border-radius: 10px;
                padding: 0 20px;
                letter-spacing: 1px;
            }}
            QPushButton:hover {{
                border-color: #c9a84c44;
                color: {GOLD};
            }}
        """)
        restart_btn.clicked.connect(self.restart_clicked.emit)
        root.addWidget(restart_btn, 0, Qt.AlignmentFlag.AlignLeft)

    def show_movies(self, movies: list[dict], genre: dict, score: int, total: int):
        from Trabajadores import TrabajadorImagen
        self.sub_lbl.setText(f"{score}/{total} coincidencias  ·  {genre['icon']} {genre['name']}")
        self._poster_labels = {}
        self._img_workers   = []
        self._clear_movies()

        for i, m in enumerate(movies):
            self.movies_layout.addWidget(self._movie_card(m, i + 1))
        self.movies_layout.addStretch()

        for m in movies:
            if m.get("poster_path"):
                w = TrabajadorImagen(str(m["id"]), m["poster_path"])
                w.done.connect(self._on_poster)
                self._img_workers.append(w)
                w.start()

    def show_error(self, msg: str):
        self._clear_movies()
        err = QFrame()
        err.setStyleSheet("background:#2e0d0d; border:1px solid #7a2a2a; border-radius:8px;")
        QVBoxLayout(err).addWidget(make_label(f"⚠  {msg}", 13, RED_NO))
        self.movies_layout.addWidget(err)
        self.movies_layout.addStretch()

    def _clear_movies(self):
        while self.movies_layout.count():
            item = self.movies_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def _movie_card(self, m: dict, rank: int) -> QFrame:
        card = make_card_frame()
        row  = QHBoxLayout(card)
        row.setContentsMargins(16, 16, 16, 16)
        row.setSpacing(16)

        poster = QLabel()
        poster.setFixedSize(60, 90)
        poster.setStyleSheet(f"background:{CARD_BORDER}; border-radius:6px; border:none;")
        poster.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._poster_labels[str(m["id"])] = poster
        row.addWidget(poster)

        info = QVBoxLayout()
        info.setSpacing(4)

        rank_lbl = make_label(f"#{rank} RECOMENDACIÓN", 9, GOLD)
        rank_lbl.setStyleSheet(f"color:{GOLD}; letter-spacing:2px; background:transparent;")
        info.addWidget(rank_lbl)
        info.addWidget(make_label(m.get("title", "Sin título"), 16, TEXT_PRIMARY, family="Georgia"))

        year   = (m.get("release_date") or "")[:4]
        rating = m.get("vote_average", 0)
        info.addWidget(make_label(f"{year}   ★ {rating:.1f}", 12, TEXT_DIM))

        overview = m.get("overview") or "Sin sinopsis disponible."
        if len(overview) > 180:
            overview = overview[:177] + "..."
        info.addWidget(make_label(overview, 12, TEXT_MUTED))

        row.addLayout(info, 1)
        return card

    def _on_poster(self, movie_id: str, pix: QPixmap):
        lbl = self._poster_labels.get(movie_id)
        if lbl:
            lbl.setPixmap(pix)
            lbl.setStyleSheet("border-radius:6px; border:none; background:transparent;")
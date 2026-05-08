"""
SRP: MainWindow sólo orquesta la navegación y el flujo de estado.
No contiene lógica de UI ni de negocio; delega en pantallas y workers.
DIP: depende de abstracciones (workers, señales), no de implementaciones directas de servicios.
"""
from PyQt6.QtWidgets import QMainWindow, QStackedWidget

from config import ESTILO_BASE, DATOS_ARBOL
from UI import GenreScreen, QuestionScreen, LoadingScreen, ResultsScreen
from Trabajadores import TrabajadorIA, TrabajadorTMDB

PREGUNTAS_ARBOL = DATOS_ARBOL["tree_questions"]

_PANTALLAS = ("genre", "question", "loading", "results")


class VentanaPrincipal(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("CineMatch — Recomendador de Películas")
        self.setMinimumSize(700, 620)
        self.setStyleSheet(ESTILO_BASE)

        # Estado de la sesión
        self._genero   = None
        self._preguntas_arbol = []
        self._respuestas = []
        self._puntuacion   = 0
        self._fase   = "tree"    # "tree" | "ai"
        self._preguntas_ia   = []
        self._idx_ia  = 0
        self._trabajador  = None 

        self._stack = QStackedWidget()
        self.setCentralWidget(self._stack)

        self._s_genre    = GenreScreen()
        self._s_question = QuestionScreen()
        self._s_loading  = LoadingScreen()
        self._s_results  = ResultsScreen()

        for screen in (self._s_genre, self._s_question, self._s_loading, self._s_results):
            self._stack.addWidget(screen)

        self._s_genre.genre_selected.connect(self._al_genero)
        self._s_question.answered.connect(self._al_responder)
        self._s_results.restart_clicked.connect(self._reiniciar)

        self._mostrar("genre")

    # ── Navegación ───────────────────────────────────────────────────────────

    def _mostrar(self, name: str):
        self._stack.setCurrentIndex(_PANTALLAS.index(name))

    # ── Handlers de flujo ────────────────────────────────────────────────────

    def _al_genero(self, genre: dict):
        self._genero   = genre
        self._preguntas_arbol = list(PREGUNTAS_ARBOL[genre["id"]])
        self._respuestas = []
        self._puntuacion   = 0
        self._fase   = "tree"
        self._preguntas_ia   = []
        self._idx_ia  = 0

        self._s_question.set_genre(genre)
        self._s_question.ai_badge.hide()
        self._mostrar("question")
        self._renderizar_pregunta()

    def _al_responder(self, yes: bool):
        if yes:
            self._puntuacion += 1
        self._respuestas.append(yes)

        if self._fase == "tree":
            if len(self._respuestas) < len(self._preguntas_arbol):
                self._renderizar_pregunta()
            else:
                self._decidir_estrategia()
        else:
            self._idx_ia += 1
            ia_agotada = self._idx_ia >= len(self._preguntas_ia)
            limite_ia  = len(self._respuestas) >= len(self._preguntas_arbol) + 5
            if ia_agotada or limite_ia:
                self._buscar_peliculas()
            else:
                self._renderizar_pregunta()

    def _renderizar_pregunta(self):
        if self._fase == "tree":
            q      = self._preguntas_arbol[len(self._respuestas)]
            total  = len(self._preguntas_arbol)
            is_ai  = False
        else:
            q      = self._preguntas_ia[self._idx_ia]
            total  = len(self._preguntas_arbol) + len(self._preguntas_ia)
            is_ai  = True

        current = len(self._respuestas) + 1
        self._s_question.set_question(q, current, total, self._respuestas, is_ai)

    def _decidir_estrategia(self):
        tree_score = sum(self._respuestas[: len(self._preguntas_arbol)])
        if tree_score <= 1:
            self._buscar_peliculas()
        else:
            self._lanzar_ia()

    # ── Workers ───────────────────────────────────────────────────────────────

    def _lanzar_ia(self):
        self._s_loading.set_message("La IA está preparando preguntas personalizadas...")
        self._mostrar("loading")
        w = TrabajadorIA(
            self._genero["name"],
            self._preguntas_arbol,
            self._respuestas[: len(self._preguntas_arbol)],
        )
        w.done.connect(self._al_preguntas_ia)
        w.error.connect(self._al_error_ia)
        self._trabajador = w
        w.start()

    def _al_preguntas_ia(self, questions: list):
        self._preguntas_ia  = questions
        self._idx_ia = 0
        self._fase  = "ai"
        self._mostrar("question")
        self._renderizar_pregunta()

    def _al_error_ia(self, _: str):
        self._buscar_peliculas()

    def _buscar_peliculas(self):
        self._s_loading.set_message("Buscando las mejores películas para ti...")
        self._mostrar("loading")
        w = TrabajadorTMDB(
            self._genero["id"],
            self._respuestas,
            self._preguntas_arbol,
            self._puntuacion,
            len(self._respuestas),
        )
        w.done.connect(self._al_peliculas)
        w.error.connect(self._al_error_tmdb)
        self._trabajador = w
        w.start()

    def _al_peliculas(self, movies: list):
        self._s_results.show_movies(movies, self._genero, self._puntuacion, len(self._respuestas))
        self._mostrar("results")

    def _al_error_tmdb(self, msg: str):
        self._s_results.show_error(f"Error al conectar con TMDB: {msg}")
        self._mostrar("results")

    # ── Reset ─────────────────────────────────────────────────────────────────

    def _reiniciar(self):
        self._genero   = None
        self._respuestas = []
        self._puntuacion   = 0
        self._mostrar("genre")
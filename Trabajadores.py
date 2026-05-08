
import requests
from PyQt6.QtCore import QThread, pyqtSignal, Qt
from PyQt6.QtGui import QPixmap, QImage

from ServicioAI import ServicioPreguntasIA
from ServicioTMDB import ServicioTMDB
from config import RUTA_IMAGEN


class TrabajadorIA(QThread):
    done  = pyqtSignal(list)   # list[str] — preguntas generadas
    error = pyqtSignal(str)

    def __init__(self, nombre_genero: str, preguntas_arbol: list[str], respuestas_arbol: list[bool]):
        super().__init__()
        self._nombre_genero   = nombre_genero
        self._preguntas_arbol = preguntas_arbol
        self._respuestas_arbol= respuestas_arbol
        self._servicio        = ServicioPreguntasIA()

    def run(self):
        try:
            preguntas = self._servicio.generar_preguntas(
                self._nombre_genero, self._preguntas_arbol, self._respuestas_arbol
            )
            if not preguntas:
                self.error.emit("Sin preguntas generadas")
            else:
                self.done.emit(preguntas)
        except Exception as exc:
            self.error.emit(str(exc))


class TrabajadorTMDB(QThread):
    done  = pyqtSignal(list)   # list[dict] — películas
    error = pyqtSignal(str)

    def __init__(
        self,
        genre_id: int,
        answers: list[bool],
        tree_qs: list[str],
        score: int,
        total: int,
    ):
        super().__init__()
        self._genre_id = genre_id
        self._answers  = answers
        self._tree_qs  = tree_qs
        self._score    = score
        self._total    = total
        self._servicio = ServicioTMDB()

    def run(self):
        try:
            movies = self._servicio.obtener_peliculas(
                self._genre_id, self._answers, self._tree_qs,
                self._score, self._total,
            )
            if not movies:
                self.error.emit("Sin resultados de TMDB")
            else:
                self.done.emit(movies)
        except Exception as exc:
            self.error.emit(str(exc))


class TrabajadorImagen(QThread):
    done = pyqtSignal(str, QPixmap)   # (movie_id, pixmap)

    def __init__(self, movie_id: str, path: str):
        super().__init__()
        self._movie_id = movie_id
        self._path     = path

    def run(self):
        try:
            resp = requests.get(RUTA_IMAGEN + self._path, timeout=8)
            img  = QImage()
            img.loadFromData(resp.content)
            pix  = QPixmap.fromImage(img).scaled(
                60, 90,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            self.done.emit(self._movie_id, pix)
        except Exception:
            pass

import requests
from config import CLAVE_TMDB, TMDB_BASE, DATOS_ARBOL


class ServicioTMDB:
    """Construye parámetros y consulta la API de TMDB."""

    BASE_PARAMS      = DATOS_ARBOL["base_params"]
    PERFILES_PREG    = DATOS_ARBOL["question_profiles"]

    # ── Interfaz pública ────────────────────────────────────────────────────

    def obtener_peliculas(
        self,
        genre_id: int,
        answers: list[bool],
        tree_questions: list[str],
        score: int,
        total: int,
    ) -> list[dict]:
        params = self._construir_parametros(genre_id, answers, tree_questions, score, total)
        movies = self._descubrir(params)

        if not movies and "with_keywords" in params:
            params_clean = self._quitar_keywords(params)
            movies = self._descubrir(params_clean)

        return movies

    # ── Construcción de parámetros ───────────────────────────────────────────

    def _construir_parametros(self, genre_id, answers, questions, score, total) -> str:
        base     = self.BASE_PARAMS[genre_id]
        profiles = self.PERFILES_PREG[genre_id]

        extra_genres   = set(base["genres"])
        extra_keywords = []

        tree_answers = answers[: len(questions)]
        for i, ans in enumerate(tree_answers):
            if ans and i < len(profiles):
                extra_genres.update(profiles[i]["genres"])
                extra_keywords.extend(profiles[i]["keywords"])

        genres_str = ",".join(str(g) for g in sorted(extra_genres))
        unique_kw  = list(dict.fromkeys(extra_keywords))[:3]
        kw_str     = ",".join(str(k) for k in unique_kw)

        ratio      = score / max(total, 1)
        min_rating = 7.0 if ratio >= 0.7 else (6.0 if ratio >= 0.4 else 5.5)
        sort_by    = "vote_average.desc" if ratio >= 0.5 else "popularity.desc"

        params = (
            f"with_genres={genres_str}"
            f"&sort_by={sort_by}"
            f"&vote_count.gte={base['min_votes']}"
            f"&vote_average.gte={min_rating}"
        )
        if kw_str:
            params += f"&with_keywords={kw_str}"
        return params

    # ── Llamadas HTTP ────────────────────────────────────────────────────────

    def _descubrir(self, params: str) -> list[dict]:
        url  = f"{TMDB_BASE}/discover/movie?api_key={CLAVE_TMDB}&language=es-ES&{params}&page=1"
        resp = requests.get(url, timeout=10)
        return (resp.json().get("results") or [])[:5]

    @staticmethod
    def _quitar_keywords(params: str) -> str:
        return "&".join(p for p in params.split("&") if not p.startswith("with_keywords"))
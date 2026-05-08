
from groq import Groq
from config import CLAVE_GROQ


class ServicioPreguntasIA:
    """Genera preguntas de sí/no personalizadas usando un LLM."""

    MODELO      = "llama-3.3-70b-versatile"
    MAX_TOKENS  = 500

    def __init__(self):
        self._cliente = Groq(api_key=CLAVE_GROQ)

    def generar_preguntas(
        self,
        nombre_genero: str,
        preguntas_arbol: list[str],
        respuestas_arbol: list[bool],
    ) -> list[str]:
        prompt   = self._construir_prompt(nombre_genero, preguntas_arbol, respuestas_arbol)
        response = self._cliente.chat.completions.create(
            model=self.MODELO,
            max_tokens=self.MAX_TOKENS,
            messages=[{"role": "user", "content": prompt}],
        )
        raw_text = response.choices[0].message.content
        return self._parsear_preguntas(raw_text, set(preguntas_arbol))

    # ── Helpers privados ─────────────────────────────────────────────────────

    def _construir_prompt(self, nombre_genero, preguntas, respuestas) -> str:
        prev = "\n".join(
            f"{q}: {'Sí' if a else 'No'}"
            for q, a in zip(preguntas, respuestas)
        )
        return (
            f"Eres un sistema de recomendación de películas. "
            f"El usuario tiene como género favorito: {nombre_genero}.\n"
            f"Sus respuestas previas fueron:\n{prev}\n\n"
            f"Genera exactamente 5 preguntas de SÍ o NO (en español) para profundizar "
            f"en sus gustos específicos de este género.\n"
            f"REGLAS:\n"
            f"- Las preguntas DEBEN ser diferentes a las anteriores\n"
            f"- Solo preguntas de SÍ o NO\n"
            f"- Cada pregunta en una línea\n"
            f"- Sin numeración ni viñetas\n"
            f"- Enfocadas en preferencias cinematográficas del género\n\n"
            f"Responde SOLO con las 5 preguntas, una por línea."
        )

    @staticmethod
    def _parsear_preguntas(text: str, usadas: set[str]) -> list[str]:
        lines = [l.strip() for l in text.split("\n") if "?" in l and len(l.strip()) > 10]
        return [l for l in lines if l not in usadas][:5]
# Post 01 · Exploración del Open Data de SkillCorner (Liga ACB)

**Formato:** publicación con documento. Subir `carrusel.pdf` con el título "Tracking abierto de la Liga ACB: primera exploración".

**Antes de publicar:**
- Cambiar `[@Miguel]` y `[@SkillCorner]` por las menciones reales.
- Poner la URL del repositorio en `[enlace al repo]` y en `REPO` dentro de `carrusel.py`, y regenerar el PDF.
- Hacer público el repositorio en GitHub y crear el tag `post-01`.

---

Por fin hay tracking de baloncesto en abierto fuera de la NBA. Y es de la Liga ACB.

SkillCorner ha publicado datos de posición de 10 partidos de la ACB 2025-26, sacados del vídeo de la televisión, junto con las jugadas que su modelo detecta en ellos y agregados de toda la temporada. Con licencia MIT y una documentación muy cuidada.

Mi tesis en la UCLM trata de reconocer jugadas automáticamente a partir de datos de tracking. Hasta ahora, como casi toda la investigación en este campo, he trabajado con una única fuente pública: SportVU, de la NBA 2015-16. Que una empresa libere datos así es una aportación enorme al estado del arte. Permite reproducir trabajos, comparar métodos y comprobar si lo aprendido en la NBA funciona en otras ligas. Gracias, [@Miguel] y [@SkillCorner].

He dedicado unos días a explorarlo. Lo que más me ha gustado:

→ 8,3 millones de posiciones de jugador, y cada una dice cuánto fiarse de ella: si la cámara ve al jugador (el 80% de las veces) o su posición está estimada, y con qué margen de error.

→ La cámara sigue al balón. Cerca de él se ve a casi 9 de cada 10 jugadores; a más de 15 metros, solo a 1 de cada 4. Es un detalle importante a la hora de entrenar modelos.

→ 4.586 acciones etiquetadas con su frame exacto: 1.520 pick and roll con su cobertura defensiva, 1.103 bloqueos indirectos, 660 penetraciones… Justo lo que hace falta para entrenar y evaluar el reconocimiento de jugadas.

Las etiquetas las genera un modelo, no un anotador humano, así que conviene tomarlas como referencia y no como verdad absoluta.

He dejado en abierto una libreta con la descarga, la extracción y esta primera exploración, por si a alguien le sirve como punto de partida: [enlace al repo]

En próximas publicaciones: un pick and roll reconstruido frame a frame, la calidad del tracking de televisión y cómo se comportan mis modelos fuera de la NBA.

Datos: SkillCorner Open Data · github.com/SkillCorner/opendata-basketball

#Baloncesto #SportsAnalytics #LigaACB #OpenData #Tracking #DataScience

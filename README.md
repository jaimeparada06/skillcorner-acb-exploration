# Explorando el tracking abierto de la Liga ACB

Análisis del [Open Data de baloncesto de SkillCorner](https://github.com/SkillCorner/opendata-basketball): tracking de 10 partidos de la Liga ACB 2025-26 sacado del vídeo de televisión, las acciones que detecta su modelo (pick and roll, bloqueos indirectos, penetraciones, tiros…) y agregados de 293 partidos de la temporada.

Hasta ahora, casi toda la investigación con tracking de baloncesto se apoyaba en una sola fuente pública, SportVU (NBA 2015-16). Este repositorio va creciendo paso a paso, con una libreta por paso, y forma parte de mi tesis doctoral en la UCLM sobre reconocimiento automático de jugadas.

## Pasos

| # | Libreta | Qué contiene | Publicación |
|---|---|---|---|
| 01 | [Extracción y exploración](notebooks/01_extraccion_y_exploracion.ipynb) | Descarga, lectura de las tres capas, fiabilidad del tracking, tiros y pick and roll | [post 01](posts/01_exploracion/post.md) |

## Primeros resultados

![La cámara sigue al balón](figuras/01/f2_deteccion_distancia_balon.png)

- **8,3 millones de posiciones de jugador**, cada una con su fiabilidad. El 80% las ve la cámara (error medio de 0,9 ft) y el resto se estiman (4,8 ft).
- **La cámara sigue al balón.** A menos de 10 ft del balón se detecta al 89% de los jugadores; a más de 50 ft, a uno de cada cuatro.
- **4.586 acciones etiquetadas al frame**, entre ellas 1.520 pick and roll con su cobertura defensiva.
- **Dos cosas a revisar en el tracking:** `ball.isDetected` vale 0 en todos los frames, y hay `predError` negativos en el 1,4% de las posiciones.

## Cómo reproducirlo

Hace falta Python 3.10 o superior y [Git LFS](https://git-lfs.com/).

```bash
git clone https://github.com/jaimeparada06/skillcorner-acb-exploration.git && cd skillcorner-acb-exploration
git lfs install
git clone https://github.com/SkillCorner/opendata-basketball.git
cd opendata-basketball && git lfs pull && cd ..
python -m venv .venv && source .venv/bin/activate      # en Windows: .venv\Scripts\activate
pip install -r requirements.txt
jupyter lab notebooks/01_extraccion_y_exploracion.ipynb
```

La libreta lee los 10 partidos (unos 350 MB) en un par de minutos, guarda las figuras en `figuras/01/` y las cifras en `figuras/01/cifras.json`. A partir de ese fichero, `python posts/01_exploracion/carrusel.py` regenera el carrusel.

## Estructura

```
notebooks/     una libreta por paso
skc/           código compartido (estilo y dibujo de la pista FIBA)
figuras/NN/    figuras y cifras que genera cada libreta
posts/NN_*/    texto y carrusel de cada publicación
```

## Datos y licencia

Los datos son de **SkillCorner** y se publican con licencia MIT en [SkillCorner/opendata-basketball](https://github.com/SkillCorner/opendata-basketball). Este repositorio no los incluye: hay que descargarlos como se indica arriba. Las acciones y coberturas las genera el modelo de SkillCorner, no un anotador humano.

Jaime Parada · Universidad de Castilla-La Mancha

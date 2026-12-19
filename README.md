# Análisis de Popularidad en Spotify (TidyTuesday 2020-01-21)

Proyecto final del curso **Fundamentos de Ciencia de Datos (ISIL 2026-20)**.

## Pregunta principal
¿Qué características musicales (género, bailabilidad, energía, positividad y duración) se asocian con una mayor popularidad de las canciones en Spotify?

## Estructura del repositorio
- `data/spotify_songs.csv`: Dataset público original de TidyTuesday (2020-01-21).
- `src/analisis_spotify.py`: Script en Python (`pandas`, `matplotlib`, `seaborn`) para limpieza, cálculo de estadísticas y generación de gráficos.
- `docs/index.html`: Página web pública con los resultados y visualizaciones interactivas.
- `INFORME_TRABAJO_FINAL.md`: Borrador completo del informe escrito (listo para exportar a PDF).

## Resultados de limpieza
- **Registros iniciales:** 32,833
- **Valores faltantes eliminados:** 5
- **Duplicados por `track_id` eliminados:** 4,476
- **Registros finales limpios:** 28,350 canciones únicas

## Fuente de datos
R for Data Science — TidyTuesday (2020-01-21): [Spotify Songs Dataset](https://github.com/rfordatascience/tidytuesday/tree/main/data/2020/2020-01-21).

"""
Análisis de Datos - Spotify Songs (TidyTuesday 2020-01-21)
Curso: Fundamentos de Ciencia de Datos (ISIL 2026-20)
Autor: Estudiante ISIL
"""

import json
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Configuración visual general
sns.set_theme(style="whitegrid", palette="viridis")
plt.rcParams["figure.dpi"] = 150
plt.rcParams["savefig.bbox"] = "tight"

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "spotify_songs.csv"
ASSETS_DIR = BASE_DIR / "docs" / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)


def cargar_y_limpiar_datos(ruta: Path) -> tuple[pd.DataFrame, dict]:
    """Carga el CSV original, documenta su estado inicial y aplica limpieza."""
    df_raw = pd.read_csv(ruta)
    registros_iniciales = len(df_raw)
    nulos_iniciales = int(df_raw.isna().sum().sum())

    # 1. Eliminar filas con valores faltantes en columnas clave de texto
    df = df_raw.dropna(subset=["track_name", "track_artist", "track_album_name"]).copy()

    # 2. Eliminar duplicados por track_id (una misma canción en varias playlists)
    # Conservamos la primera aparición para evitar sesgos de conteo
    duplicados_track_id = int(df.duplicated(subset=["track_id"]).sum())
    df = df.drop_duplicates(subset=["track_id"], keep="first").copy()

    # 3. Conversión de tipos y creación de variables derivadas
    df["track_album_release_date"] = pd.to_datetime(
        df["track_album_release_date"], errors="coerce"
    )
    df["release_year"] = df["track_album_release_date"].dt.year
    df["duration_min"] = df["duration_ms"] / 60000.0

    # Filtrar duraciones atípicas (< 0.5 min o > 15 min) si existieran
    df = df[(df["duration_min"] >= 0.5) & (df["duration_min"] <= 15.0)].copy()

    # Estandarizar nombre de género en formato título
    df["playlist_genre"] = df["playlist_genre"].str.upper()

    resumen_limpieza = {
        "registros_iniciales": registros_iniciales,
        "nulos_iniciales": nulos_iniciales,
        "duplicados_eliminados": duplicados_track_id,
        "registros_finales": len(df),
        "registros_removidos": registros_iniciales - len(df),
    }
    return df, resumen_limpieza


def calcular_estadisticas(df: pd.DataFrame) -> dict:
    """Calcula estadísticas descriptivas globales y por género."""
    stats_globales = {
        "total_canciones": int(len(df)),
        "total_artistas": int(df["track_artist"].nunique()),
        "popularidad_promedio": round(float(df["track_popularity"].mean()), 2),
        "popularidad_mediana": round(float(df["track_popularity"].median()), 2),
        "bailabilidad_promedio": round(float(df["danceability"].mean()), 3),
        "energia_promedio": round(float(df["energy"].mean()), 3),
        "duracion_promedio_min": round(float(df["duration_min"].mean()), 2),
    }

    por_genero = (
        df.groupby("playlist_genre")
        .agg(
            canciones=("track_id", "count"),
            popularidad_media=("track_popularity", "mean"),
            bailabilidad_media=("danceability", "mean"),
            energia_media=("energy", "mean"),
            valencia_media=("valence", "mean"),
            duracion_media_min=("duration_min", "mean"),
        )
        .round(3)
        .sort_values("popularidad_media", ascending=False)
        .reset_index()
    )

    return {
        "globales": stats_globales,
        "por_genero": por_genero.to_dict(orient="records"),
    }


def generar_visualizaciones(df: pd.DataFrame) -> None:
    """Genera al menos 3 visualizaciones con título, ejes y fuente."""
    fuente = "Fuente: TidyTuesday (2020-01-21) - Spotify Songs Dataset"

    # Gráfico 1: Popularidad promedio por género musical
    plt.figure(figsize=(9, 5))
    orden = (
        df.groupby("playlist_genre")["track_popularity"]
        .mean()
        .sort_values(ascending=False)
        .index
    )
    ax = sns.barplot(
        data=df,
        x="playlist_genre",
        y="track_popularity",
        order=orden,
        errorbar=("ci", 95),
        palette="viridis",
    )
    ax.set_title("Popularidad promedio de canciones según género musical", fontsize=13, fontweight="bold")
    ax.set_xlabel("Género musical (playlist_genre)", fontsize=11)
    ax.set_ylabel("Popularidad promedio (0 - 100)", fontsize=11)
    plt.figtext(0.5, -0.04, fuente, ha="center", fontsize=9, color="gray")
    plt.savefig(ASSETS_DIR / "01_popularidad_por_genero.png")
    plt.close()

    # Gráfico 2: Relación entre Energía y Bailabilidad por género (muestra de 3,000 para legibilidad)
    muestra = df.sample(n=min(3000, len(df)), random_state=42)
    plt.figure(figsize=(9, 5.5))
    ax = sns.scatterplot(
        data=muestra,
        x="danceability",
        y="energy",
        hue="playlist_genre",
        alpha=0.55,
        s=28,
    )
    ax.set_title("Relación entre Bailabilidad y Energía por género musical", fontsize=13, fontweight="bold")
    ax.set_xlabel("Bailabilidad (0.0 - 1.0)", fontsize=11)
    ax.set_ylabel("Energía (0.0 - 1.0)", fontsize=11)
    ax.legend(title="Género", bbox_to_anchor=(1.02, 1), loc="upper left")
    plt.figtext(0.5, -0.04, fuente, ha="center", fontsize=9, color="gray")
    plt.savefig(ASSETS_DIR / "02_energia_vs_bailabilidad.png")
    plt.close()

    # Gráfico 3: Evolución de la duración promedio de canciones por década/año (1980 - 2020)
    df_reciente = df[(df["release_year"] >= 1980) & (df["release_year"] <= 2020)]
    duracion_anual = df_reciente.groupby("release_year")["duration_min"].mean().reset_index()

    plt.figure(figsize=(9, 5))
    ax = sns.lineplot(data=duracion_anual, x="release_year", y="duration_min", linewidth=2.4, color="#1DB954")
    ax.set_title("Evolución de la duración promedio de las canciones (1980 - 2020)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Año de lanzamiento", fontsize=11)
    ax.set_ylabel("Duración promedio (minutos)", fontsize=11)
    plt.figtext(0.5, -0.04, fuente, ha="center", fontsize=9, color="gray")
    plt.savefig(ASSETS_DIR / "03_duracion_por_anio.png")
    plt.close()

    # Gráfico 4: Mapa de calor de correlaciones entre atributos de audio y popularidad
    cols_num = ["track_popularity", "danceability", "energy", "valence", "acousticness", "tempo", "duration_min"]
    corr = df[cols_num].corr()
    plt.figure(figsize=(8, 6))
    ax = sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0, linewidths=0.5)
    ax.set_title("Correlación entre atributos musicales y popularidad", fontsize=13, fontweight="bold")
    plt.figtext(0.5, -0.04, fuente, ha="center", fontsize=9, color="gray")
    plt.savefig(ASSETS_DIR / "04_correlacion_atributos.png")
    plt.close()


def main() -> None:
    df, resumen_limpieza = cargar_y_limpiar_datos(DATA_PATH)
    estadisticas = calcular_estadisticas(df)
    generar_visualizaciones(df)

    resultados = {
        "limpieza": resumen_limpieza,
        "estadisticas": estadisticas,
    }
    with open(BASE_DIR / "docs" / "resultados.json", "w", encoding="utf-8") as f:
        json.dump(resultados, f, indent=2, ensure_ascii=False)

    print("Análisis completado exitosamente.")
    print(json.dumps(resultados, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

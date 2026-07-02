import os

import duckdb
import polars as pl
from prefect import flow, task

CSV_PATH = "data/raw/netflix_dataset.csv"
DB_PATH = "data/transformed/netflix.duckdb"
REQUIRED_COLUMNS = {
    "show_id", "type", "title", "director", "cast", "country",
    "date_added", "release_year", "rating", "duration", "listed_in", "description",
}


def _validate_columns(df: pl.DataFrame) -> None:
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Columnas faltantes en CSV: {sorted(missing)}")


@task(name="ingest-netflix")
def ingest_data() -> pl.DataFrame:
    """
    Lee netflix_dataset.csv con Polars, valida tipos, limpia y escribe en DuckDB.
    """
    if not os.path.exists(CSV_PATH):
        raise FileNotFoundError(f"No se encontró el dataset: {CSV_PATH}")

    try:
        df = pl.read_csv(
            CSV_PATH,
            infer_schema_length=10000,
            null_values=["", "N/A"],
        )
    except pl.exceptions.ComputeError as e:
        raise ValueError(f"Error al leer CSV: {e}") from e

    _validate_columns(df)

    df = (
        df
        .with_columns(
            pl.col("date_added")
            .str.to_date("%B %d, %Y", strict=False)
            .alias("date_added"),
            pl.col("release_year").cast(pl.Int32, strict=False),
            pl.col("duration")
            .str.extract(r"(\d+)\s*min", 1)
            .cast(pl.Int32, strict=False)
            .alias("duration_minutes"),
            pl.col("duration")
            .str.extract(r"(\d+)\s*Season", 1)
            .cast(pl.Int32, strict=False)
            .alias("season_count"),
            pl.col("country")
            .str.split(",")
            .list.first()
            .str.strip_chars()
            .alias("primary_country"),
            pl.col("listed_in")
            .str.split(",")
            .list.first()
            .str.strip_chars()
            .alias("primary_genre"),
        )
        .filter(pl.col("title").is_not_null())
        .filter(pl.col("show_id").is_not_null())
        .unique(subset=["show_id"])
        .rename({"type": "content_type"})
    )

    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    con = duckdb.connect(DB_PATH)
    try:
        con.execute("CREATE SCHEMA IF NOT EXISTS raw")
        con.register("_netflix_df", df.to_pandas())
        con.execute("CREATE OR REPLACE TABLE raw.netflix_titles AS SELECT * FROM _netflix_df")
    finally:
        con.close()

    print(f"Ingesta completada: {df.shape[0]} filas, {df.shape[1]} columnas")
    return df


@flow(name="Ingest Netflix")
def ingest_flow():
    ingest_data()


if __name__ == "__main__":
    ingest_flow()

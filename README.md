# IEI095 Big Data — Netflix Content Pipeline
## Instituto Santo Tomás, Sede Arica · 2026-1

Pipeline end-to-end con Modern Data Stack para el catálogo de Netflix.

| Capa | Herramienta |
|---|---|
| Ingesta | Polars |
| Transformación | dbt Core + DuckDB |
| Orquestación | Prefect |
| Visualización | Plotly + Dash |

## Inicio rápido

```bash
docker compose up --build
```

Tras el arranque:

- **Dashboard:** http://localhost:8050
- **Prefect UI:** http://localhost:4200
- **Jupyter Lab:** http://localhost:8888

El servicio `pipeline-runner` ejecuta automáticamente: ingesta Polars → `dbt run` → `dbt test` → verificación.

## Comandos Make

```bash
make build      # Construir imágenes Docker
make verify     # Verificar dependencias
make ingest     # Solo ingesta Polars
make pipeline   # Pipeline completo (ingesta + dbt + verify)
make dashboard  # Levantar dashboard
make dbt-run    # Solo dbt run
make dbt-test   # Solo dbt test
make dbt-docs   # Generar y servir documentación dbt
make clean      # Limpiar artefactos generados
```

## Modelo Multidimensional

### Cubo de datos: Catálogo Netflix

El pipeline implementa un **esquema estrella** sobre el dataset `netflix_dataset.csv`.

#### Dimensiones

| Dimensión | Tabla | Descripción |
|-----------|-------|-------------|
| Fecha | `dim_date` | Fecha de incorporación al catálogo (`date_added`) |
| Tipo | `dim_type` | Movie / TV Show |
| País | `dim_country` | País principal del título |
| Rating | `dim_rating` | Clasificación de contenido (PG, TV-MA, etc.) |
| Género | `dim_genre` | Género principal (`listed_in`) |

#### Medidas

| Medida | Descripción |
|--------|-------------|
| `title_count` | Cantidad de títulos |
| `movie_count` | Cantidad de películas |
| `tv_show_count` | Cantidad de series |
| `avg_duration_minutes` | Duración media (películas) |
| `avg_release_year` | Año de estreno promedio |

#### Tablas de hechos

| Tabla | Granularidad | Uso |
|-------|--------------|-----|
| `fct_netflix_catalog` | Un registro por `show_id` | Hechos a nivel título con FKs a dimensiones |
| `fct_netflix_monthly` | Mes × tipo × país × rating × género | Agregados para dashboard y análisis |

#### Diagrama (esquema estrella)

```text
                    dim_date
                       |
    dim_type ---- fct_netflix_catalog ---- dim_country
                       |
              dim_rating + dim_genre

fct_netflix_monthly (agregado desde staging + dimensiones)
```

Para generar el diagrama interactivo de dbt:

```bash
make dbt-docs
```

O si make dbt-docs falla, ejecutar directamente el MakeFile
```bash
docker compose run --rm -p 8080:8080 pipeline bash -c "cd dbt_project && dbt docs generate --profiles-dir . && dbt docs serve --profiles-dir . --port 8080 --host 0.0.0.0"
```

Abrir http://localhost:8080

## Estructura del repositorio

```text
data/raw/netflix_dataset.csv     # Dataset fuente
data/transformed/netflix.duckdb  # DuckDB (raw + analytics)
flows/ingest.py                  # Ingesta Polars
flows/pipeline.py                # Orquestación Prefect
dbt_project/models/              # Staging, dimensiones y facts
dashboard/app.py                 # Dashboard Dash
```

## Integrante(s)

- Nombre: Sebastian Espinoza
- Sección: Nose

import subprocess

import duckdb
from prefect import flow, task

from flows.ingest import ingest_data

DB_PATH = "data/transformed/netflix.duckdb"


@task(name="run-dbt", retries=1)
def run_dbt():
    for cmd in (["dbt", "run", "--profiles-dir", "."], ["dbt", "test", "--profiles-dir", "."]):
        result = subprocess.run(
            cmd,
            cwd="dbt_project",
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            raise RuntimeError(result.stderr or result.stdout)
        print(result.stdout)
    print("dbt run y dbt test completados")


@task(name="verify-output")
def verify_output():
    con = duckdb.connect(DB_PATH, read_only=True)
    try:
        catalog_count = con.execute(
            "SELECT COUNT(*) FROM analytics.fct_netflix_catalog"
        ).fetchone()[0]
        monthly_count = con.execute(
            "SELECT COUNT(*) FROM analytics.fct_netflix_monthly"
        ).fetchone()[0]
    finally:
        con.close()

    assert catalog_count > 0, "fct_netflix_catalog está vacía"
    assert monthly_count > 0, "fct_netflix_monthly está vacía"
    print(f"Fact tables OK: catalog={catalog_count}, monthly={monthly_count}")


@flow(name="Netflix Full Pipeline", log_prints=True)
def netflix_pipeline():
    ingest_data()
    run_dbt()
    verify_output()
    print("Pipeline completo: CSV -> DuckDB raw -> dbt -> analytics")


if __name__ == "__main__":
    netflix_pipeline()

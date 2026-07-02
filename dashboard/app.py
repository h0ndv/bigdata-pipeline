import duckdb
import dash
import plotly.express as px
from dash import Input, Output, callback, dcc, html

DB_PATH = "data/transformed/netflix.duckdb"

con = duckdb.connect(DB_PATH, read_only=True)
df = con.execute("SELECT * FROM analytics.fct_netflix_monthly").df()
con.close()

app = dash.Dash(__name__, title="Netflix Dashboard")

app.layout = html.Div(
    style={"fontFamily": "sans-serif", "padding": "20px"},
    children=[
        html.H2("Netflix Content Dashboard", style={"color": "#E50914"}),
        html.Div(
            [
                html.Div(
                    [
                        html.Label("Tipo", style={"fontWeight": "bold"}),
                        dcc.Dropdown(
                            id="type-filter",
                            options=[{"label": t, "value": t} for t in sorted(df["type_name"].dropna().unique())],
                            multi=True,
                            placeholder="Todos los tipos...",
                        ),
                    ],
                    style={"width": "30%", "display": "inline-block", "marginRight": "3%"},
                ),
                html.Div(
                    [
                        html.Label("País", style={"fontWeight": "bold"}),
                        dcc.Dropdown(
                            id="country-filter",
                            options=[{"label": c, "value": c} for c in sorted(df["country_name"].dropna().unique())],
                            multi=True,
                            placeholder="Todos los países...",
                        ),
                    ],
                    style={"width": "30%", "display": "inline-block", "marginRight": "3%"},
                ),
                html.Div(
                    [
                        html.Label("Rating", style={"fontWeight": "bold"}),
                        dcc.Dropdown(
                            id="rating-filter",
                            options=[{"label": r, "value": r} for r in sorted(df["rating"].dropna().unique())],
                            multi=True,
                            placeholder="Todos los ratings...",
                        ),
                    ],
                    style={"width": "30%", "display": "inline-block"},
                ),
            ],
            style={"marginBottom": "20px"},
        ),
        html.Div(id="kpi-row", style={"display": "flex", "gap": "20px", "marginBottom": "20px"}),
        dcc.Graph(id="titles-by-month-chart"),
        dcc.Graph(id="rating-distribution-chart"),
        dcc.Graph(id="top-countries-chart"),
        dcc.Graph(id="movies-vs-tv-chart"),
    ],
)


def _filter_data(types, countries, ratings):
    filtered = df.copy()
    if types:
        filtered = filtered[filtered["type_name"].isin(types)]
    if countries:
        filtered = filtered[filtered["country_name"].isin(countries)]
    if ratings:
        filtered = filtered[filtered["rating"].isin(ratings)]
    return filtered


@callback(
    Output("kpi-row", "children"),
    Output("titles-by-month-chart", "figure"),
    Output("rating-distribution-chart", "figure"),
    Output("top-countries-chart", "figure"),
    Output("movies-vs-tv-chart", "figure"),
    Input("type-filter", "value"),
    Input("country-filter", "value"),
    Input("rating-filter", "value"),
)
def update_dashboard(types, countries, ratings):
    filtered = _filter_data(types, countries, ratings)

    total_titles = int(filtered["title_count"].sum())
    total_movies = int(filtered["movie_count"].sum())
    movie_pct = (total_movies / total_titles * 100) if total_titles else 0
    avg_duration = filtered["avg_duration_minutes"].mean()
    avg_year = filtered["avg_release_year"].mean()

    kpi_style = {
        "background": "#f5f5f5",
        "border": "1px solid #E50914",
        "borderRadius": "8px",
        "padding": "16px 24px",
        "textAlign": "center",
        "flex": "1",
    }
    kpis = [
        html.Div([html.H3(f"{total_titles:,}", style={"color": "#E50914"}), html.P("Títulos")], style=kpi_style),
        html.Div([html.H3(f"{movie_pct:.1f}%", style={"color": "#E50914"}), html.P("Películas")], style=kpi_style),
        html.Div(
            [html.H3(f"{avg_duration:.0f} min" if avg_duration == avg_duration else "N/A", style={"color": "#E50914"}), html.P("Duración media")],
            style=kpi_style,
        ),
        html.Div(
            [html.H3(f"{avg_year:.0f}" if avg_year == avg_year else "N/A", style={"color": "#E50914"}), html.P("Año estreno promedio")],
            style=kpi_style,
        ),
    ]

    monthly = (
        filtered.groupby(["month", "type_name"], as_index=False)["title_count"]
        .sum()
        .sort_values("month")
    )
    titles_fig = px.bar(
        monthly,
        x="month",
        y="title_count",
        color="type_name",
        title="Títulos agregados por mes y tipo",
        labels={"title_count": "Títulos", "month": "Mes", "type_name": "Tipo"},
    )

    rating_df = filtered.groupby("rating", as_index=False)["title_count"].sum()
    rating_fig = px.pie(
        rating_df,
        names="rating",
        values="title_count",
        title="Distribución por rating",
    )

    country_df = (
        filtered.groupby("country_name", as_index=False)["title_count"]
        .sum()
        .sort_values("title_count", ascending=False)
        .head(15)
    )
    countries_fig = px.bar(
        country_df,
        x="title_count",
        y="country_name",
        orientation="h",
        title="Top 15 países por títulos",
        labels={"title_count": "Títulos", "country_name": "País"},
    )

    type_monthly = (
        filtered.groupby("month", as_index=False)[["movie_count", "tv_show_count"]]
        .sum()
        .sort_values("month")
    )
    type_monthly = type_monthly.melt(id_vars="month", var_name="tipo", value_name="conteo")
    type_monthly["tipo"] = type_monthly["tipo"].map(
        {"movie_count": "Movie", "tv_show_count": "TV Show"}
    )
    evolution_fig = px.line(
        type_monthly,
        x="month",
        y="conteo",
        color="tipo",
        markers=True,
        title="Evolución mensual: películas vs series",
        labels={"conteo": "Títulos", "month": "Mes", "tipo": "Tipo"},
    )

    return kpis, titles_fig, rating_fig, countries_fig, evolution_fig


if __name__ == "__main__":
    app.run(debug=False, host="0.0.0.0", port=8050)

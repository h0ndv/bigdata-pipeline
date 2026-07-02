-- Fact table: un registro por título con FKs a dimensiones

SELECT
    s.show_id,
    s.date_added_key,
    dt.type_key,
    dc.country_key,
    dr.rating_key,
    dg.genre_key,
    s.release_year,
    s.duration_minutes,
    s.season_count

FROM {{ ref('stg_netflix_titles') }} AS s
LEFT JOIN {{ ref('dim_type') }} AS dt
    ON s.content_type = dt.type_name
LEFT JOIN {{ ref('dim_country') }} AS dc
    ON s.primary_country = dc.country_name
LEFT JOIN {{ ref('dim_rating') }} AS dr
    ON s.rating = dr.rating
LEFT JOIN {{ ref('dim_genre') }} AS dg
    ON s.primary_genre = dg.genre_name

-- Fact table agregada: resumen mensual por tipo, país, rating y género

SELECT
    DATE_TRUNC('month', s.date_added) AS month,
    dt.type_name,
    dc.country_name,
    dr.rating,
    dg.genre_name,
    COUNT(*) AS title_count,
    COUNT(*) FILTER (WHERE s.content_type = 'Movie') AS movie_count,
    COUNT(*) FILTER (WHERE s.content_type = 'TV Show') AS tv_show_count,
    AVG(s.duration_minutes) AS avg_duration_minutes,
    AVG(s.release_year) AS avg_release_year

FROM {{ ref('stg_netflix_titles') }} AS s
LEFT JOIN {{ ref('dim_type') }} AS dt
    ON s.content_type = dt.type_name
LEFT JOIN {{ ref('dim_country') }} AS dc
    ON s.primary_country = dc.country_name
LEFT JOIN {{ ref('dim_rating') }} AS dr
    ON s.rating = dr.rating
LEFT JOIN {{ ref('dim_genre') }} AS dg
    ON s.primary_genre = dg.genre_name

WHERE s.date_added IS NOT NULL

GROUP BY 1, 2, 3, 4, 5
ORDER BY 1, 2, 3, 4, 5

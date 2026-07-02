-- Capa staging: estandariza nombres y genera claves naturales

SELECT
    show_id,
    content_type,
    title,
    director,
    "cast",
    country,
    COALESCE(NULLIF(TRIM(primary_country), ''), 'Unknown') AS primary_country,
    date_added,
    CAST(strftime(date_added, '%Y%m%d') AS INTEGER) AS date_added_key,
    release_year,
    COALESCE(NULLIF(TRIM(rating), ''), 'Unknown') AS rating,
    duration,
    duration_minutes,
    season_count,
    listed_in,
    COALESCE(NULLIF(TRIM(primary_genre), ''), 'Unknown') AS primary_genre,
    description

FROM {{ source('raw', 'netflix_titles') }}

WHERE title IS NOT NULL
  AND show_id IS NOT NULL

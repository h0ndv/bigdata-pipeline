SELECT
    DENSE_RANK() OVER (ORDER BY primary_genre) AS genre_key,
    primary_genre AS genre_name

FROM (
    SELECT DISTINCT primary_genre
    FROM {{ ref('stg_netflix_titles') }}
    WHERE primary_genre IS NOT NULL
)

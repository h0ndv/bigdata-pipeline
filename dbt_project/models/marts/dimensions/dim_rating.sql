SELECT
    DENSE_RANK() OVER (ORDER BY rating) AS rating_key,
    rating

FROM (
    SELECT DISTINCT rating
    FROM {{ ref('stg_netflix_titles') }}
    WHERE rating IS NOT NULL
)

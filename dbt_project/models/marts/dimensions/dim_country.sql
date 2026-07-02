SELECT
    DENSE_RANK() OVER (ORDER BY primary_country) AS country_key,
    primary_country AS country_name

FROM (
    SELECT DISTINCT primary_country
    FROM {{ ref('stg_netflix_titles') }}
    WHERE primary_country IS NOT NULL
)

SELECT
    DENSE_RANK() OVER (ORDER BY content_type) AS type_key,
    content_type AS type_name

FROM (
    SELECT DISTINCT content_type
    FROM {{ ref('stg_netflix_titles') }}
    WHERE content_type IS NOT NULL
)

SELECT DISTINCT
    date_added_key AS date_key,
    date_added AS full_date,
    EXTRACT(year FROM date_added) AS year,
    EXTRACT(month FROM date_added) AS month,
    EXTRACT(quarter FROM date_added) AS quarter

FROM {{ ref('stg_netflix_titles') }}

WHERE date_added IS NOT NULL
  AND date_added_key IS NOT NULL

{{ config(materialized='table') }}

WITH date_range AS (
    SELECT
        DATEADD(day, seq, '2020-01-01') AS date
    FROM (
        SELECT seq4() * 10000 + seq4() * 1000 + seq4() * 100 + seq4() * 10 + seq4() AS seq
        FROM table(generator(rowcount => 10000))
    )
    WHERE date <= CURRENT_DATE
)

SELECT
    ROW_NUMBER() OVER (ORDER BY date) AS date_id,
    date,
    YEAR(date) AS year,
    MONTH(date) AS month,
    DAY(date) AS day,
    QUARTER(date) AS quarter,
    DAYOFWEEK(date) AS day_of_week,
    DAYOFYEAR(date) AS day_of_year,
    CASE
        WHEN DAYOFWEEK(date) IN (1, 7) THEN TRUE
        ELSE FALSE
    END AS is_weekend,
    CASE
        WHEN date = CURRENT_DATE THEN TRUE
        ELSE FALSE
    END AS is_today
FROM date_range
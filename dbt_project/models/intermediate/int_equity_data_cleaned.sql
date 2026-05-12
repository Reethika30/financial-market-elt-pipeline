{{ config(materialized='table') }}

WITH ranked_data AS (
    SELECT
        symbol,
        date,
        open,
        high,
        low,
        close,
        volume,
        extracted_at,
        ROW_NUMBER() OVER (PARTITION BY symbol, date ORDER BY extracted_at DESC) AS rn
    FROM {{ ref('stg_equity_data') }}
)

SELECT
    symbol,
    date,
    open,
    high,
    low,
    close,
    volume,
    extracted_at
FROM ranked_data
WHERE rn = 1  -- Keep only the most recent extraction for each symbol-date pair
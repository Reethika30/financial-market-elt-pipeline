{{ config(materialized='view') }}

SELECT
    symbol,
    date,
    open,
    high,
    low,
    close,
    volume,
    extracted_at
FROM {{ source('raw', 'RAW_EQUITY_DATA') }}
WHERE date >= '2020-01-01'  -- Filter for recent data
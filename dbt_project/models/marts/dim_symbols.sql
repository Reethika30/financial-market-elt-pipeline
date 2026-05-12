{{ config(materialized='table') }}

SELECT
    ROW_NUMBER() OVER (ORDER BY symbol) AS symbol_id,
    symbol,
    symbol AS symbol_name,
    CURRENT_TIMESTAMP AS created_at,
    CURRENT_TIMESTAMP AS updated_at
FROM (
    SELECT DISTINCT symbol
    FROM {{ ref('int_equity_data_cleaned') }}
)
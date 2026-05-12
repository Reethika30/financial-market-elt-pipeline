{{ config(severity='error') }}

SELECT *
FROM {{ ref('stg_equity_data') }}
WHERE
    symbol IS NULL OR
    date IS NULL OR
    open IS NULL OR
    high IS NULL OR
    low IS NULL OR
    close IS NULL OR
    volume IS NULL
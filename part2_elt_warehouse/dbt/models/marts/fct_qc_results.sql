-- Backward-compatible model name for consumers. See the new receipt_status values.
select * from {{ ref('qc_reporting') }}

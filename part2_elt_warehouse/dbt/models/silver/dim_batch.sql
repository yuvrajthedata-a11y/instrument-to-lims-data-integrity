select batch_id, product_code, process_version, eln_entry_id, mfg_date
from {{ ref('stg_benchling__batches') }}

select upper(trim(batch_id)) as batch_id, product_code, process_version, eln_entry_id, mfg_date::date as mfg_date
from {{ source('benchling', 'batches') }}

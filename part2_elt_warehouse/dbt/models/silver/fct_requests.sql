-- The demo has one requested result per sample and test.
select sample_id, test_code, batch_id, product_code, study_type
from {{ ref('stg_lims__sample_worklist') }}

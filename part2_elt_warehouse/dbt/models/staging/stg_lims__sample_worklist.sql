select sample_id, upper(trim(batch_id)) as batch_id, product_code, study_type, upper(test_code) as test_code
from {{ source('lims', 'sample_worklist') }}

-- Integrity: fails if LIMS holds more than one ACTIVE result for a sample/test (duplicate transfer).
select sample_id, test_code, count(*) as n
from {{ ref('stg_lims__results') }}
group by sample_id, test_code
having count(*) > 1

-- Closed synthetic snapshot. Apply approved due times to a live worklist.
select w.sample_id, w.test_code
from {{ ref('stg_lims__sample_worklist') }} w
left join {{ ref('stg_lims__results') }} r using (sample_id, test_code)
where r.lims_result_id is null

-- One row per request. Never pick a winner from duplicate records.
with counts as (
 select sample_id, test_code, count(*) as active_count
 from {{ ref('fct_active_results') }} group by sample_id, test_code
)
select w.sample_id, w.test_code, w.batch_id, w.product_code, w.study_type,
 b.process_version, coalesce(c.active_count,0) as active_count,
 r.lims_result_id, r.source_version, r.reported_value, r.reported_text,
 r.unit, r.sst_status, r.transferred_at, r.interface_id,
 case when c.active_count is null then 'Missing'
      when c.active_count > 1 then 'Duplicate'
      when b.batch_id is null then 'Missing batch'
      when r.field_check <> 'OK' then r.field_check
      when coalesce(r.sst_status,'') <> 'Pass' then 'Suitability'
      else 'Single valid format' end as receipt_status
from {{ ref('fct_requests') }} w
left join counts c on w.sample_id=c.sample_id and w.test_code=c.test_code
left join {{ ref('fct_active_results') }} r
 on c.active_count=1 and w.sample_id=r.sample_id and w.test_code=r.test_code
left join {{ ref('dim_batch') }} b on w.batch_id=b.batch_id

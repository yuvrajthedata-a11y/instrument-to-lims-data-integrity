-- One active result per sample/test, enriched with batch context from Benchling.
select
    w.sample_id, w.batch_id, w.product_code, b.process_version, w.study_type, w.test_code,
    r.reported_value, r.reported_text, r.unit, r.sst_status, r.source_version, r.interface_id, r.transferred_at,
    case when r.lims_result_id is null then 'Pending / not received' else 'Received' end as receipt_status
from {{ ref('stg_lims__sample_worklist') }} w
left join {{ ref('stg_lims__results') }}     r on w.sample_id = r.sample_id and w.test_code = r.test_code
left join {{ ref('stg_benchling__batches') }} b on w.batch_id = b.batch_id

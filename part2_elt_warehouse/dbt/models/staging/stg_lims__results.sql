select
    lims_result_id, sample_id, upper(test_code) as test_code,
    reported_value::float as reported_value, reported_text, unit,
    source_version::int as source_version, sst_status, result_status,
    interface_id, spec_version, transferred_at::timestamp_ntz as transferred_at
from {{ source('lims', 'results') }}
where coalesce(_fivetran_deleted, false) = false
  and result_status = 'Active'          -- superseded versions stay in RAW for the audit trail

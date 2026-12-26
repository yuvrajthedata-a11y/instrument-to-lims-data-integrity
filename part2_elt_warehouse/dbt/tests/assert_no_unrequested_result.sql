select r.* from {{ ref('fct_active_results') }} r
left join {{ ref('fct_requests') }} w on w.sample_id=r.sample_id and w.test_code=r.test_code
where w.sample_id is null

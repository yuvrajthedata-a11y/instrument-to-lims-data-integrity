select sample_id, test_code, count(*) as row_count from {{ ref('qc_reporting') }}
group by sample_id, test_code
having count(*) <> 1 or sample_id is null or test_code is null

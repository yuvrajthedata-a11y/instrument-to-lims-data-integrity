select test_code, receipt_status, count(*) as requests
from {{ ref('qc_reporting') }}
group by test_code, receipt_status

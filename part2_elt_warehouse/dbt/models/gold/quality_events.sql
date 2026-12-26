-- No supported sample-to-event key exists in this snapshot.
select record_number, record_type, title, state, root_cause, linked_capa
from {{ ref('stg_veeva__quality_events') }}

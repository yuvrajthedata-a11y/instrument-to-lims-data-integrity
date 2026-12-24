select record_number, record_type, title, state, root_cause, linked_capa
from {{ source('veeva', 'quality_events') }}

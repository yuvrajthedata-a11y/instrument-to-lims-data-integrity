select * from {{ ref('fct_active_results') }} where field_check <> 'OK'

-- Keep every active row so a retry cannot disappear during aggregation.
select lims_result_id, sample_id, test_code, reported_value, reported_text,
       unit, source_version, sst_status, interface_id, transferred_at,
       case
         when source_version is null or source_version < 1 then 'Version'
         when test_code is null or test_code not in ('SEC_MAIN','SEC_HMW','POTENCY','VG_TITER') then 'Method'
         when unit is null or unit <> case when test_code='VG_TITER' then 'vg/mL' else '%' end then 'Unit'
         when reported_text is not null then
           case when test_code='SEC_HMW' and reported_text='<0.1' and reported_value is null
                then 'OK' else 'Qualifier' end
         when reported_value is null then 'Missing value'
         when test_code='SEC_HMW' and reported_value < 0.1 then 'Qualifier'
         when test_code in ('SEC_MAIN','SEC_HMW') and reported_value <> round(reported_value,1) then 'Precision'
         when test_code='POTENCY' and reported_value <> round(reported_value,0) then 'Precision'
         when test_code='VG_TITER' and reported_value <= 0 then 'Titer'
         when test_code='VG_TITER' and round(reported_value / power(10,floor(log(10,reported_value))-2),8)
           <> round(reported_value / power(10,floor(log(10,reported_value))-2),0) then 'Precision'
         else 'OK' end as field_check
from {{ ref('stg_lims__results') }}

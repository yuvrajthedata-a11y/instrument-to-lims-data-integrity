# Fivetran connectors (Extract + Load only – data lands unchanged in RAW)
| Source | Connector | Method | Destination | Owner |
|---|---|---|---|---|
| LIMS (SQL Server) | SQL Server | CDC | `RAW_LIMS` | EDA sets up; data steward defines tables/columns in scope |
| Benchling ELN | PostgreSQL | Logical replication | `RAW_BENCHLING` | EDA |
| Veeva Vault QMS | Veeva Vault | Incremental API | `RAW_VEEVA` | EDA |

**Data steward's job here:** when reporting needs a new column (for example `source_version` from LIMS), confirm the business meaning, ask EDA to add it to the connector schema, then add it to the dbt staging model and tests.
Fivetran metadata `_fivetran_synced` drives dbt source freshness; `_fivetran_deleted` is filtered in staging.

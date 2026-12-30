# DataVault — Banking Transaction Intelligence & Medallion Pipeline Monitor

An end-to-end **Banking Transaction Intelligence & Medallion Pipeline Monitor** built with **Snowflake**, **FastAPI**, and **React**.

One common gap in data engineering projects is stopping at SQL transformations without showing how operations, finance, and compliance teams actually consume the data. DataVault closes that full loop—from raw data ingestion through cleansing and deduplication to a live monitoring UI with pipeline audit observability.

---

## Architecture

```text
+--------------------+     +-----------------------+     +------------------------------------------+
|  Synthetic Data    |     |  Snowflake Internal   |     |          Snowflake Medallion DW          |
|  Generator (CSV)   | --> |  Stage (@S3/Internal) | --> |  RAW     -> BRONZE -> SILVER -> GOLD     |
+--------------------+     +-----------------------+     +------------------------------------------+
                                                                              |
                                                                              v
+--------------------+     +-----------------------+     +------------------------------------------+
|  React Frontend    |     |   FastAPI Backend     |     |   Audit & Observability                  |
|  (Vite + Recharts) | <-- |  (JWT Auth + SQL API) | <-- |   AUDIT.PIPELINE_EXECUTION_LOG           |
+--------------------+     +-----------------------+     +------------------------------------------+

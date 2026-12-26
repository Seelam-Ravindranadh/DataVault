# DataVault
### Real-Time Banking Transaction Intelligence Platform

> Secure Data. Intelligent Insights. Smarter Banking.

DataVault is a cloud-native, full-stack banking data engineering and transaction intelligence platform. It combines a React + Vite enterprise dashboard with a Python FastAPI backend, AWS S3 cloud storage, and a Snowflake medallion data warehouse (`RAW` → `BRONZE` → `SILVER` → `GOLD` → `AUDIT`) to centralize, validate, monitor, and analyze multi-channel financial transactions.

---

## Project Theme & Vision

Modern banks process millions of daily transactions across disconnected channels—UPI, NEFT/RTGS, ATM, Credit/Debit Cards, Internet Banking, and Mobile Banking. DataVault bridges the gap between software engineering and cloud data engineering by providing a single, governed intelligence platform where banking operations teams and data engineers can:

- Monitor live transaction flows and channel performance.
- Track end-to-end ETL/ELT pipeline health from source systems to Snowflake.
- Enforce automated data quality validation and source-to-target reconciliation.
- Review rule-based suspicious transaction alerts for risk oversight.

---

## The Problem We Are Solving

Financial institutions frequently struggle with fragmented, delayed, and inconsistent transaction data:

1. Data Silos Across Source Systems: Customer, account, and payment records live separately in MySQL, Oracle, and external REST APIs, making unified reporting slow and error-prone.
2. Delayed Financial Visibility: Legacy batch jobs delay daily transaction summaries, failure tracking, and channel analytics.
3. Poor Data Quality & Reconciliation Gaps: Duplicate transaction IDs, null amounts, invalid statuses, and missing customer references skew executive reports and compliance audits.
4. Lack of Pipeline Observability: Operations teams often have no centralized UI to track whether S3 uploads, Snowpipe loads, or Bronze/Silver/Gold transformations succeeded or failed.
5. Manual Fraud & Anomaly Triage: Without configurable, rule-based monitoring, unusually high-value transactions, rapid transaction bursts, and repeated failures can go unnoticed.

---

## Key Features & Modules

| Module | Description |
|---|---|
| Authentication & Protected Routes | JWT-based login via FastAPI (`/api/auth/login`), role-aware session handling, and protected dashboard routes. |
| Executive Dashboard | KPI cards (Total, Successful, Failed, Pending, Suspicious Transactions, Total & Average Value) plus interactive charts for daily trends and payment channel breakdowns. |
| Transaction Management | Searchable, filterable, paginated ledger displaying masked account numbers, channel, currency, status badges, and source system. |
| Customer Management | Consolidated customer directory with masked account details, account types, transaction counts, and cumulative spend. |
| Data Ingestion Monitoring | Tracks ingestion runs across MySQL, Oracle, and REST APIs—showing file names, record counts (received/loaded/failed), timestamps, and status. |
| Pipeline Monitoring | End-to-end visibility across Bronze ingestion, Silver cleansing, and Gold aggregation stages, including execution history and error logs. |
| Data Quality Monitoring | Monitors duplicate records, null values, invalid transactions, missing customer references, and validation success rates. |
| Rule-Based Fraud Monitoring | Flags suspicious patterns (high-value transactions, velocity checks, unusual locations) with risk levels (`LOW`–`CRITICAL`) and analyst review status updates. |
| Reports & Exports | Daily/monthly transaction summaries, failure reports, customer transaction histories, and CSV export support. |
| Settings | Centralized workspace and environment configuration overview. |

> Note: The fraud monitoring module implements configurable rule-based alerts for operational review and does not perform automated account blocking or certified financial fraud decisions.

---

## Technology Stack

### Frontend
- React 18 – Component-based UI architecture
- Vite – Fast development server (`http://localhost:5175`) and optimized production builds
- React Router DOM – Client-side navigation and protected routing
- Axios – Centralized HTTP client (`src/services/api.js`) with interceptors and token injection
- Recharts – Interactive data visualizations (line, area, bar, and donut charts)
- Lucide React – Clean enterprise iconography

### Backend & Data Engineering
- Python 3.11+ & FastAPI – High-performance REST API with automatic Swagger docs (`/docs`)
- Snowflake (`BANKING_DW`) – Cloud data warehouse using a medallion schema (`RAW`, `BRONZE`, `SILVER`, `GOLD`, `AUDIT`)
- AWS S3 (`boto3`) – Cloud staging for CSV, JSON, and Parquet files
- Snowpipe, Streams & Tasks – Automated ingestion, Change Data Capture (CDC), and scheduled SQL processing
- Pandas & Pydantic – Data manipulation and strict request/response validation
- JWT & Passlib – Stateless token authentication and password hashing
- dbt Core & Apache Airflow (optional/planned) – Modular SQL transformations, data testing, and cross-system orchestration

---

## Benefits & Advantages

- Single Source of Truth: Consolidates multi-channel banking transactions into a governed Snowflake warehouse with clear Bronze/Silver/Gold separation.
- Cost-Efficient Cloud Architecture: Uses an `X-Small` Snowflake virtual warehouse with 60-second auto-suspend to minimize compute credit consumption while scaling seamlessly when workloads grow.
- Data Privacy by Design: Masks sensitive account numbers (`XXXX-1234`) in API responses and UI tables, and keeps credentials strictly out of version control via `.env` and `.gitignore`.
- Higher Data Trust: Built-in reconciliation and audit tables (`DATA_INGESTION_LOG`, `PIPELINE_EXECUTION_LOG`, `DATA_QUALITY_LOG`) make failures traceable and recoverable.
- Full-Stack Observability: Connects backend data engineering pipelines directly to a clean React dashboard so both engineers and business stakeholders share real-time visibility.

---

## Local Setup

### Prerequisites
- Node.js 18+ and npm
- Python 3.11+
- Running DataVault FastAPI backend on `http://localhost:8000`

### Installation & Run

```powershell
cd C:\Projects\DataVault\frontend
npm install
copy .env.example .env
npm run dev

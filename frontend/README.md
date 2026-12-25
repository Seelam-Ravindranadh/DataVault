# DataVault Frontend

DataVault is a React/Vite frontend for a real-time banking transaction intelligence platform.

## Technology

- React 18
- Vite
- React Router
- Axios
- Recharts
- Lucide React

## Setup

```bash
cd C:\Projects\DataVault\frontend
npm install
copy .env.example .env
npm run dev
```

Open `http://localhost:5173`.

## Environment

Set `VITE_API_BASE_URL` to the FastAPI API root. The default is `http://localhost:8000/api`.

## Modules

The application includes dashboard, transactions, customers, data ingestion, pipeline monitoring, data quality, rule-based fraud monitoring, reports, and settings.

## Backend

API requests are centralized in `src/services/api.js` and module service files. The frontend does not substitute hardcoded data for successful API responses. If an endpoint is unavailable, the relevant page displays an error or empty state.

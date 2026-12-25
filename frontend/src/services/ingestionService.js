import api from './api';
export const ingestionService = {
  start: () => api.post('/ingestion/start'),
  status: () => api.get('/ingestion/status'),
  history: (params) => api.get('/ingestion/history', { params }),
};

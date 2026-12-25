import api from './api';
export const pipelineService = {
  run: () => api.post('/pipeline/run'),
  status: () => api.get('/pipeline/status'),
  history: (params) => api.get('/pipeline/history', { params }),
};

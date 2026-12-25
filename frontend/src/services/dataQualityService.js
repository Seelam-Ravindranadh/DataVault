import api from './api';
export const dataQualityService = {
  summary: () => api.get('/data-quality/summary'),
  issues: (params) => api.get('/data-quality/issues', { params }),
};

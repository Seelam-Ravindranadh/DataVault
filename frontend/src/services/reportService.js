import api from './api';
export const reportService = {
  daily: (params) => api.get('/reports/daily', { params }),
  monthly: (params) => api.get('/reports/monthly', { params }),
  customers: (params) => api.get('/reports/customer-transactions', { params }),
  failures: (params) => api.get('/reports/failures', { params }),
};

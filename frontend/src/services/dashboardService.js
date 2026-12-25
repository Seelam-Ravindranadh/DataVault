import api from './api';
export const dashboardService = {
  summary: () => api.get('/dashboard/summary'),
  trends: () => api.get('/dashboard/transaction-trends'),
  channels: () => api.get('/dashboard/payment-channel-summary'),
};

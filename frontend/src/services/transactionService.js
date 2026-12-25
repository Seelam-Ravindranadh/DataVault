import api from './api';
export const transactionService = {
  list: (params) => api.get('/transactions', { params }),
  details: (id) => api.get(`/transactions/${encodeURIComponent(id)}`),
};

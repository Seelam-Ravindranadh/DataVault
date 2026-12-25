import api from './api';
export const fraudService = {
  transactions: (params) => api.get('/fraud/transactions', { params }),
  summary: () => api.get('/fraud/summary'),
  updateReview: (id, body) => api.patch(`/fraud/transactions/${encodeURIComponent(id)}/review`, body),
};

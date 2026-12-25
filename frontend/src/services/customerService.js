import api from './api';
export const customerService = {
  list: (params) => api.get('/customers', { params }),
  details: (id) => api.get(`/customers/${encodeURIComponent(id)}`),
};

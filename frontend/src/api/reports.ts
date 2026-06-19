import api from './axios'
export const getSalesReport = (p?: object) => api.get('/reports/sales/', { params: p })
export const getPurchaseReport = (p?: object) => api.get('/reports/purchases/', { params: p })
export const getExpenseReport = (p?: object) => api.get('/reports/expenses/', { params: p })
export const getCashFlowReport = (p?: object) => api.get('/reports/cash-flow/', { params: p })
export const getBranchPerformance = (p?: object) => api.get('/reports/branch-performance/', { params: p })

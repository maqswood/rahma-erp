import api from './axios'

export const getPurchases = (p?: object) =>
  api.get('/operations/purchases/', { params: p })

export const createPurchase = (d: object) =>
  api.post('/operations/purchases/', d)

export const advancePurchase = (id: string) =>
  api.post(`/operations/purchases/${id}/advance/`)


// =====================
// BRANCH REQUESTS
// =====================

export const getBranchRequests = (p?: object) =>
  api.get('/operations/requests/', { params: p })

export const createBranchRequest = (d: object) =>
  api.post('/operations/requests/', d)

export const advanceBranchRequest = (id: string) =>
  api.post(`/operations/requests/${id}/advance/`)


// =====================
// DELIVERIES
// =====================

export const getDeliveries = (p?: object) =>
  api.get('/operations/deliveries/', { params: p })

export const createDelivery = (d: object) =>
  api.post('/operations/deliveries/', d)

export const advanceDelivery = (id: string) =>
  api.post(`/operations/deliveries/${id}/advance/`)


// =====================
// DAILY REPORTS
// =====================

export const getDailyReports = (p?: object) =>
  api.get('/operations/daily-reports/', { params: p })

export const createDailyReport = (d: object) =>
  api.post('/operations/daily-reports/', d)


// =====================
// EXPENSES
// =====================

export const getExpenses = (p?: object) =>
  api.get('/operations/expenses/', { params: p })

export const createExpense = (d: object) =>
  api.post('/operations/expenses/', d)

export const advanceExpense = (id: string) =>
  api.post(`/operations/expenses/${id}/advance/`)


// =====================
// CASH COLLECTIONS
// =====================

export const getCashCollections = (p?: object) =>
  api.get('/operations/cash-collections/', { params: p })

export const createCashCollection = (d: object) =>
  api.post('/operations/cash-collections/', d)
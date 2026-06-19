import api from './axios'
export const getProducts = (params?: object) => api.get('/products/', { params })
export const createProduct = (data: object) => api.post('/products/', data)
export const updateProduct = (id: string, data: object) => api.patch(`/products/${id}/`, data)
export const getCategories = () => api.get('/products/categories/')
export const getUnits = () => api.get('/products/units/')

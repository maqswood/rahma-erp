import { format as dateFnsFormat } from 'date-fns'

export const formatDate = (d: string) => {
  try { return dateFnsFormat(new Date(d), 'dd MMM yyyy') } catch { return d }
}

export const formatMoney = (n: number | string) =>
  new Intl.NumberFormat('en-SA', { style: 'currency', currency: 'SAR' }).format(Number(n))

export const formatNumber = (n: number | string) =>
  new Intl.NumberFormat('en-SA').format(Number(n))

import React, { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import api from '../../api/axios'
import { PageHeader } from '../../components/common/PageHeader'
import { Spinner } from '../../components/common/Spinner'
import { Modal } from '../../components/common/Modal'
import { formatMoney, formatDate } from '../../utils/format'
import { useForm, useFieldArray } from 'react-hook-form'

type Tab = 'accounts' | 'journal' | 'banks'

export default function AccountingPage() {
  const [tab, setTab] = useState<Tab>('journal')
  const [jOpen, setJOpen] = useState(false)
  const qc = useQueryClient()

  const accounts = useQuery({ queryKey: ['accounts'], queryFn: () => api.get('/accounting/accounts/') })
  const journals = useQuery({ queryKey: ['journals'], queryFn: () => api.get('/accounting/journal-entries/') })
  const banks = useQuery({ queryKey: ['banks'], queryFn: () => api.get('/accounting/bank-accounts/') })

  const { register, handleSubmit, control, reset, watch } = useForm({
    defaultValues: {
      voucher_number: '',
      entry_date: '',
      description: '',
      lines: [
        { account: '', branch: '', debit: 0, credit: 0, description: '' },
        { account: '', branch: '', debit: 0, credit: 0, description: '' },
      ]
    }
  })
  const { fields, append, remove } = useFieldArray({ control, name: 'lines' })
  const lines = watch('lines')
  const totalDebit = lines.reduce((s: number, l: any) => s + Number(l.debit || 0), 0)
  const totalCredit = lines.reduce((s: number, l: any) => s + Number(l.credit || 0), 0)
  const isBalanced = Math.abs(totalDebit - totalCredit) < 0.01

  const createJournal = useMutation({
    mutationFn: (d: any) => api.post('/accounting/journal-entries/', d),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['journals'] }); setJOpen(false); reset() }
  })

  const acctList = accounts.data?.data?.results || accounts.data?.data || []
  const journalList = journals.data?.data?.results || journals.data?.data || []
  const bankList = banks.data?.data?.results || banks.data?.data || []

  const TABS: { key: Tab; label: string }[] = [
    { key: 'journal', label: '📒 Journal Entries' },
    { key: 'accounts', label: '🗂 Chart of Accounts' },
    { key: 'banks', label: '🏦 Bank Accounts' },
  ]

  return (
    <div>
      <PageHeader title="Accounting"
        action={tab === 'journal' && (
          <button className="btn-primary" onClick={() => { reset(); setJOpen(true) }}>+ Journal Entry</button>
        )} />

      <div className="flex gap-2 mb-6 border-b border-gray-200">
        {TABS.map(t => (
          <button key={t.key} onClick={() => setTab(t.key)}
            className={`px-4 py-2 text-sm font-medium border-b-2 -mb-px transition-colors ${tab === t.key ? 'border-brand text-brand' : 'border-transparent text-gray-500 hover:text-gray-700'}`}>
            {t.label}
          </button>
        ))}
      </div>

      {tab === 'journal' && (
        journals.isLoading ? <Spinner /> : (
          <div className="card p-0 table-container">
            <table>
              <thead><tr><th>Voucher</th><th>Date</th><th>Description</th><th>Posted</th></tr></thead>
              <tbody>
                {journalList.map((j: any) => (
                  <tr key={j.id}>
                    <td className="font-mono font-medium">{j.voucher_number}</td>
                    <td>{formatDate(j.entry_date)}</td>
                    <td>{j.description}</td>
                    <td>{j.is_posted ? <span className="badge-green">Posted</span> : <span className="badge-gray">Draft</span>}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )
      )}

      {tab === 'accounts' && (
        accounts.isLoading ? <Spinner /> : (
          <div className="card p-0 table-container">
            <table>
              <thead><tr><th>Code</th><th>Name</th><th>Type</th><th>Control</th></tr></thead>
              <tbody>
                {acctList.map((a: any) => (
                  <tr key={a.id}>
                    <td className="font-mono font-semibold">{a.account_code}</td>
                    <td>{a.account_name}</td>
                    <td className="capitalize text-gray-500">{a.account_type_name}</td>
                    <td>{a.is_control_account ? <span className="badge-blue">Control</span> : '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )
      )}

      {tab === 'banks' && (
        banks.isLoading ? <Spinner /> : (
          <div className="card p-0 table-container">
            <table>
              <thead><tr><th>Bank</th><th>Account Name</th><th>Account #</th><th>IBAN</th><th>Currency</th></tr></thead>
              <tbody>
                {bankList.map((b: any) => (
                  <tr key={b.id}>
                    <td className="font-medium">{b.bank_name}</td>
                    <td>{b.account_name}</td>
                    <td className="font-mono">{b.account_number}</td>
                    <td className="font-mono text-xs">{b.iban || '—'}</td>
                    <td>{b.currency}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )
      )}

      {/* Journal Entry Modal */}
      <Modal isOpen={jOpen} onClose={() => setJOpen(false)} title="New Journal Entry" size="xl">
        <form onSubmit={handleSubmit((d) => createJournal.mutate(d))} className="space-y-4">
          <div className="grid grid-cols-3 gap-4">
            <div><label className="label">Voucher # *</label><input className="input" {...register('voucher_number', { required: true })} /></div>
            <div><label className="label">Date *</label><input className="input" type="date" {...register('entry_date', { required: true })} /></div>
            <div className="col-span-1"><label className="label">Description *</label><input className="input" {...register('description', { required: true })} /></div>
          </div>

          {/* Lines */}
          <div>
            <div className="flex justify-between items-center mb-2">
              <label className="label mb-0">Journal Lines</label>
              <button type="button" className="text-brand text-sm hover:underline"
                onClick={() => append({ account: '', branch: '', debit: 0, credit: 0, description: '' })}>
                + Add Line
              </button>
            </div>
            <div className="overflow-x-auto">
              <table className="min-w-full text-sm">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="text-left p-2 text-xs text-gray-500 w-48">Account *</th>
                    <th className="text-left p-2 text-xs text-gray-500 w-28">Debit</th>
                    <th className="text-left p-2 text-xs text-gray-500 w-28">Credit</th>
                    <th className="text-left p-2 text-xs text-gray-500">Note</th>
                    <th className="w-6"></th>
                  </tr>
                </thead>
                <tbody>
                  {fields.map((field, idx) => (
                    <tr key={field.id} className="border-b border-gray-100">
                      <td className="p-1">
                        <select className="input text-sm" {...register(`lines.${idx}.account`, { required: true })}>
                          <option value="">Select…</option>
                          {acctList.map((a: any) => (
                            <option key={a.id} value={a.id}>{a.account_code} — {a.account_name}</option>
                          ))}
                        </select>
                      </td>
                      <td className="p-1">
                        <input className="input text-sm" type="number" step="0.01" min="0"
                          {...register(`lines.${idx}.debit`, { valueAsNumber: true })} />
                      </td>
                      <td className="p-1">
                        <input className="input text-sm" type="number" step="0.01" min="0"
                          {...register(`lines.${idx}.credit`, { valueAsNumber: true })} />
                      </td>
                      <td className="p-1">
                        <input className="input text-sm" placeholder="optional" {...register(`lines.${idx}.description`)} />
                      </td>
                      <td className="p-1">
                        {fields.length > 2 && (
                          <button type="button" onClick={() => remove(idx)} className="text-red-400 hover:text-red-600">×</button>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
                <tfoot className="bg-gray-50 font-semibold text-sm">
                  <tr>
                    <td className="p-2 text-gray-500">Totals</td>
                    <td className="p-2">{formatMoney(totalDebit)}</td>
                    <td className="p-2">{formatMoney(totalCredit)}</td>
                    <td colSpan={2} className="p-2">
                      {isBalanced
                        ? <span className="badge-green">Balanced ✓</span>
                        : <span className="badge-red">Diff: {formatMoney(Math.abs(totalDebit - totalCredit))}</span>}
                    </td>
                  </tr>
                </tfoot>
              </table>
            </div>
          </div>

          <div className="flex gap-2 justify-end pt-2 border-t border-gray-100">
            <button type="button" className="btn-secondary" onClick={() => setJOpen(false)}>Cancel</button>
            <button type="submit" className="btn-primary" disabled={createJournal.isPending || !isBalanced}>
              {createJournal.isPending ? 'Saving…' : 'Save Entry'}
            </button>
          </div>
        </form>
      </Modal>
    </div>
  )
}

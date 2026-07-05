import React, { useState, useEffect } from 'react'
import api from '../api/axios'
import toast from 'react-hot-toast'
import { useNavigate } from 'react-router-dom'
import { Save, User } from 'lucide-react'

const fields = [
  { name: 'name',                  label: 'Full Name',                type: 'text',   placeholder: 'e.g. Ravi Kumar',           span: false },
  { name: 'age',                   label: 'Age',                      type: 'number', placeholder: 'e.g. 28',                   span: false },
  { name: 'occupation',            label: 'Occupation',               type: 'text',   placeholder: 'e.g. Software Engineer',    span: false },
  { name: 'monthly_income',        label: 'Monthly Income (₹)',       type: 'number', placeholder: 'e.g. 75000',                span: false },
  { name: 'fixed_expenses',        label: 'Fixed Expenses (₹)',       type: 'number', placeholder: 'Rent, EMI, subscriptions',  span: false },
  { name: 'variable_expenses',     label: 'Variable Expenses (₹)',    type: 'number', placeholder: 'Food, transport, shopping', span: false },
  { name: 'existing_savings',      label: 'Existing Savings (₹)',     type: 'number', placeholder: 'e.g. 50000',                span: false },
  { name: 'total_debt',            label: 'Total Debt (₹)',           type: 'number', placeholder: 'e.g. 100000',               span: false },
  { name: 'financial_goal',        label: 'Financial Goal',           type: 'text',   placeholder: 'e.g. Buy a car, Emergency fund', span: true },
  { name: 'goal_amount',           label: 'Goal Amount (₹)',          type: 'number', placeholder: 'e.g. 500000',               span: false },
  { name: 'goal_timeframe_months', label: 'Goal Timeframe (months)',  type: 'number', placeholder: 'e.g. 24',                   span: false },
]

const defaults = {
  name: '', age: '', occupation: '', monthly_income: '',
  fixed_expenses: '0', variable_expenses: '0',
  existing_savings: '0', total_debt: '0',
  financial_goal: '', goal_amount: '', goal_timeframe_months: '',
  expense_details: '',
}

export default function Profile() {
  const [form, setForm] = useState(defaults)
  const [loading, setLoading] = useState(false)
  const [fetching, setFetching] = useState(true)
  const navigate = useNavigate()

  useEffect(() => {
    api.get('/profile')
      .then(({ data }) => {
        setForm({ ...defaults, ...Object.fromEntries(Object.entries(data).map(([k, v]) => [k, v ?? ''])) })
      })
      .catch(() => {})
      .finally(() => setFetching(false))
  }, [])

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    try {
      const payload = { ...form }
      ;['age','monthly_income','fixed_expenses','variable_expenses','existing_savings','total_debt','goal_amount','goal_timeframe_months']
        .forEach(k => { if (payload[k] !== '') payload[k] = Number(payload[k]) })
      await api.post('/profile', payload)
      toast.success('Profile saved!')
      navigate('/dashboard')
    } catch (err) {
      const detail = err.response?.data?.detail
      toast.error(Array.isArray(detail) ? detail.map(d => d.msg).join(', ') : detail || 'Save failed')
    } finally {
      setLoading(false)
    }
  }

  if (fetching) return (
    <div className="flex justify-center mt-20">
      <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-blue-600" />
    </div>
  )

  return (
    <div className="max-w-2xl mx-auto px-4 py-8">
      <div className="flex items-center gap-3 mb-6">
        <div className="bg-blue-100 text-blue-600 p-2 rounded-lg"><User className="w-5 h-5" /></div>
        <div>
          <h1 className="text-xl font-bold text-slate-800">Financial Profile</h1>
          <p className="text-slate-500 text-sm">This info is used to generate your personalized AI budget</p>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="bg-white rounded-2xl shadow-sm border border-slate-100 p-6 space-y-4">
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          {fields.map(f => (
            <div key={f.name} className={f.span ? 'sm:col-span-2' : ''}>
              <label className="block text-sm font-medium text-slate-700 mb-1">{f.label}</label>
              <input
                type={f.type}
                placeholder={f.placeholder}
                value={form[f.name]}
                onChange={e => setForm({ ...form, [f.name]: e.target.value })}
                className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                required={['name','age','occupation','monthly_income'].includes(f.name)}
              />
            </div>
          ))}

          {/* Expense Details — improves AI prompt quality */}
          <div className="sm:col-span-2">
            <label className="block text-sm font-medium text-slate-700 mb-1">
              Expense Breakdown Details
              <span className="ml-1 text-xs text-slate-400 font-normal">(optional — helps AI give better advice)</span>
            </label>
            <textarea
              rows={3}
              placeholder="e.g. Rent ₹8000, Groceries ₹3000, Fuel ₹1500, Netflix ₹500, Gym ₹1000, Medical ₹500..."
              value={form.expense_details}
              onChange={e => setForm({ ...form, expense_details: e.target.value })}
              className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none"
            />
            <p className="text-xs text-slate-400 mt-1">The more detail you provide, the more accurate your AI budget plan will be.</p>
          </div>
        </div>

        <button
          type="submit" disabled={loading}
          className="w-full flex items-center justify-center gap-2 bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2.5 rounded-lg transition disabled:opacity-60 mt-2"
        >
          <Save className="w-4 h-4" />
          {loading ? 'Saving...' : 'Save Profile'}
        </button>
      </form>
    </div>
  )
}

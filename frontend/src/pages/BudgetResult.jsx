import React, { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import api from '../api/axios'
import {
  PieChart, Pie, Cell, Tooltip, ResponsiveContainer,
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Legend,
  LineChart, Line
} from 'recharts'
import {
  ArrowLeft, TrendingUp, Lightbulb, Target, Heart,
  Scissors, CalendarCheck, Zap, MessageCircle, AlertTriangle
} from 'lucide-react'

const COLORS = ['#0ea5e9','#10b981','#f59e0b','#ef4444','#8b5cf6','#ec4899','#14b8a6','#f97316']

function ScoreGauge({ score }) {
  const color = score >= 75 ? '#10b981' : score >= 50 ? '#f59e0b' : '#ef4444'
  const label = score >= 75 ? 'Excellent' : score >= 50 ? 'Fair' : 'Needs Work'
  return (
    <div className="flex flex-col items-center">
      <div className="relative w-32 h-32">
        <svg viewBox="0 0 100 100" className="w-full h-full -rotate-90">
          <circle cx="50" cy="50" r="40" fill="none" stroke="#e2e8f0" strokeWidth="10" />
          <circle cx="50" cy="50" r="40" fill="none" stroke={color} strokeWidth="10"
            strokeDasharray={`${(score / 100) * 251.2} 251.2`} strokeLinecap="round" />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className="text-2xl font-bold" style={{ color }}>{score?.toFixed(0)}</span>
          <span className="text-xs text-slate-500">/ 100</span>
        </div>
      </div>
      <span className="text-sm font-semibold mt-1" style={{ color }}>{label}</span>
    </div>
  )
}

function Section({ title, icon, children, className = '' }) {
  return (
    <div className={`bg-white rounded-2xl border border-slate-100 shadow-sm p-6 ${className}`}>
      <h3 className="font-semibold text-slate-700 mb-4 flex items-center gap-2">{icon}{title}</h3>
      {children}
    </div>
  )
}

export default function BudgetResult() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [budget, setBudget] = useState(null)
  const [ai, setAi]     = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.get(`/budget/${id}`)
      .then(({ data }) => { setBudget(data); setAi(JSON.parse(data.ai_response)) })
      .catch(() => navigate('/dashboard'))
      .finally(() => setLoading(false))
  }, [id])

  if (loading) return (
    <div className="flex justify-center mt-20">
      <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-blue-600" />
    </div>
  )
  if (!budget || !ai) return null

  const categories      = JSON.parse(budget.expense_categories || '{}')
  const pieData         = Object.entries(categories).filter(([,v]) => v > 0).map(([k,v]) => ({ name: k, value: v }))
  const areasToReduce   = ai.areas_to_reduce || []
  const recommendations = ai.recommendations || []
  const stepPlan        = ai.step_by_step_plan || []
  const costCuts        = ai.cost_cutting_opportunities || []
  const projection      = ai.six_month_projection || null
  const isMock          = ai._mock === true

  // Build personalized vs current bar data
  const personalizedBudget = ai.personalized_budget || {}
  const budgetCompareData  = Object.keys(personalizedBudget).map(k => ({
    name: k,
    suggested: personalizedBudget[k] || 0,
    current:   categories[k] || 0,
  })).filter(d => d.suggested > 0 || d.current > 0)

  // 6-month projection line data
  const projectionData = projection ? [
    { month: 'Now',    current: 0, optimized: 0 },
    { month: '1M',     current: Math.round((projection.current_path_savings||0)/6),    optimized: Math.round((projection.optimized_path_savings||0)/6) },
    { month: '2M',     current: Math.round((projection.current_path_savings||0)/6*2),  optimized: Math.round((projection.optimized_path_savings||0)/6*2) },
    { month: '3M',     current: Math.round((projection.current_path_savings||0)/2),    optimized: Math.round((projection.optimized_path_savings||0)/2) },
    { month: '4M',     current: Math.round((projection.current_path_savings||0)/6*4),  optimized: Math.round((projection.optimized_path_savings||0)/6*4) },
    { month: '5M',     current: Math.round((projection.current_path_savings||0)/6*5),  optimized: Math.round((projection.optimized_path_savings||0)/6*5) },
    { month: '6M',     current: projection.current_path_savings||0,                    optimized: projection.optimized_path_savings||0 },
  ] : []

  return (
    <div className="max-w-5xl mx-auto px-4 py-8 space-y-6">

      {/* Back */}
      <button onClick={() => navigate('/dashboard')} className="flex items-center gap-1 text-slate-500 hover:text-slate-700 text-sm">
        <ArrowLeft className="w-4 h-4" /> Back to Dashboard
      </button>

      {/* Title + Mock Banner */}
      <div className="flex items-center justify-between flex-wrap gap-2">
        <h1 className="text-2xl font-bold text-slate-800">Budget Plan — {budget.month_year}</h1>
        {isMock && (
          <div className="flex items-center gap-2 bg-amber-50 border border-amber-200 text-amber-700 text-xs px-3 py-1.5 rounded-full">
            <AlertTriangle className="w-3.5 h-3.5" />
            Smart estimate — AI quota limit reached. Results based on your profile data.
          </div>
        )}
      </div>

      {/* Health Score + Key Stats */}
      <div className="grid grid-cols-1 sm:grid-cols-4 gap-4">
        <div className="bg-white rounded-2xl border border-slate-100 shadow-sm p-5 flex flex-col items-center">
          <p className="text-sm font-medium text-slate-500 mb-2 flex items-center gap-1">
            <Heart className="w-4 h-4 text-red-400" /> Health Score
          </p>
          <ScoreGauge score={budget.health_score} />
          <p className="text-xs text-slate-500 mt-2 text-center">{ai.health_score_explanation}</p>
        </div>
        <div className="sm:col-span-3 grid grid-cols-1 sm:grid-cols-3 gap-4">
          {[
            { label: 'Monthly Savings Target', value: `₹${(budget.monthly_savings_target||0).toLocaleString('en-IN')}`, icon: <TrendingUp className="w-5 h-5 text-green-500" />, bg: 'bg-green-50' },
            { label: 'Goal Completion',         value: `${budget.goal_completion_months || '—'} months`,                icon: <Target className="w-5 h-5 text-purple-500" />,      bg: 'bg-purple-50' },
            { label: 'Emergency Fund',           value: `${ai.emergency_fund_months?.toFixed(1) || 0} months`,          icon: <Heart className="w-5 h-5 text-blue-500" />,         bg: 'bg-blue-50' },
          ].map(s => (
            <div key={s.label} className={`${s.bg} rounded-xl p-4 border border-slate-100`}>
              <div className="flex items-center gap-2 mb-1">{s.icon}<span className="text-xs text-slate-500">{s.label}</span></div>
              <p className="text-xl font-bold text-slate-800">{s.value}</p>
            </div>
          ))}
          {/* Simple Explanation */}
          <div className="sm:col-span-3 bg-white rounded-xl p-4 border border-slate-100">
            <p className="text-sm font-medium text-slate-700 mb-1">💬 Simple Explanation</p>
            <p className="text-sm text-slate-600">{ai.simple_explanation}</p>
          </div>
        </div>
      </div>

      {/* Motivational Message */}
      {ai.motivational_message && (
        <div className="bg-gradient-to-r from-blue-600 to-indigo-600 rounded-2xl p-5 text-white flex items-start gap-3">
          <Zap className="w-6 h-6 shrink-0 mt-0.5 text-yellow-300" />
          <p className="text-sm font-medium leading-relaxed">{ai.motivational_message}</p>
        </div>
      )}

      {/* Charts Row — Pie + Bar */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
        <Section title="Current Expense Breakdown" icon={<span>🥧</span>}>
          <ResponsiveContainer width="100%" height={220}>
            <PieChart>
              <Pie data={pieData} cx="50%" cy="50%" outerRadius={80} dataKey="value" label={({ name }) => name}>
                {pieData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
              </Pie>
              <Tooltip formatter={v => `₹${v.toLocaleString('en-IN')}`} />
            </PieChart>
          </ResponsiveContainer>
        </Section>

        <Section title="Current vs Suggested Budget" icon={<span>📊</span>}>
          <ResponsiveContainer width="100%" height={220}>
            <BarChart data={budgetCompareData.slice(0, 6)} margin={{ top: 5, right: 10, left: 0, bottom: 5 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
              <XAxis dataKey="name" tick={{ fontSize: 10 }} />
              <YAxis tick={{ fontSize: 10 }} />
              <Tooltip formatter={v => `₹${v.toLocaleString('en-IN')}`} />
              <Legend />
              <Bar dataKey="current"   name="Current"   fill="#ef4444" radius={[4,4,0,0]} />
              <Bar dataKey="suggested" name="Suggested" fill="#10b981" radius={[4,4,0,0]} />
            </BarChart>
          </ResponsiveContainer>
        </Section>
      </div>

      {/* 6-Month Projection */}
      {projection && (
        <Section title="6-Month Savings Projection" icon={<CalendarCheck className="w-5 h-5 text-blue-500" />}>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-4">
            {[
              { label: 'Current Path (6 months)',   value: `₹${(projection.current_path_savings||0).toLocaleString('en-IN')}`,   color: 'text-red-600',   bg: 'bg-red-50' },
              { label: 'Optimized Path (6 months)', value: `₹${(projection.optimized_path_savings||0).toLocaleString('en-IN')}`, color: 'text-green-600', bg: 'bg-green-50' },
              { label: 'Extra Savings Possible',    value: `₹${(projection.additional_savings||0).toLocaleString('en-IN')}`,     color: 'text-blue-600',  bg: 'bg-blue-50' },
            ].map(s => (
              <div key={s.label} className={`${s.bg} rounded-xl p-3 text-center`}>
                <p className="text-xs text-slate-500 mb-1">{s.label}</p>
                <p className={`text-lg font-bold ${s.color}`}>{s.value}</p>
              </div>
            ))}
          </div>
          <div className="mb-3">
            <span className={`inline-flex items-center gap-1 px-3 py-1 rounded-full text-xs font-medium ${projection.goal_achievable ? 'bg-green-100 text-green-700' : 'bg-amber-100 text-amber-700'}`}>
              {projection.goal_achievable ? '✅ Goal achievable in 6 months' : '⚠️ Goal needs more time — keep going!'}
            </span>
          </div>
          <p className="text-sm text-slate-600 mb-4">{projection.projection_message}</p>
          {projectionData.length > 0 && (
            <ResponsiveContainer width="100%" height={180}>
              <LineChart data={projectionData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                <XAxis dataKey="month" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip formatter={v => `₹${v.toLocaleString('en-IN')}`} />
                <Legend />
                <Line type="monotone" dataKey="current"   name="Current Path"   stroke="#ef4444" strokeWidth={2} dot={false} />
                <Line type="monotone" dataKey="optimized" name="Optimized Path" stroke="#10b981" strokeWidth={2} dot={false} strokeDasharray="5 5" />
              </LineChart>
            </ResponsiveContainer>
          )}
        </Section>
      )}

      {/* Cost-Cutting Opportunities */}
      {costCuts.length > 0 && (
        <Section title="Cost-Cutting Opportunities" icon={<Scissors className="w-5 h-5 text-orange-500" />}>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            {costCuts.map((c, i) => (
              <div key={i} className="bg-orange-50 border border-orange-100 rounded-xl p-4">
                <div className="flex items-center justify-between mb-2">
                  <span className="font-semibold text-slate-700 capitalize text-sm">{c.category}</span>
                  <span className="text-green-600 font-bold text-sm">Save ₹{(c.monthly_saving||0).toLocaleString('en-IN')}/mo</span>
                </div>
                <div className="flex gap-3 text-xs text-slate-500 mb-2">
                  <span>Now: ₹{(c.current_spend||0).toLocaleString('en-IN')}</span>
                  <span>→</span>
                  <span>Target: ₹{(c.suggested_spend||0).toLocaleString('en-IN')}</span>
                </div>
                <p className="text-xs text-green-700 font-medium mb-1">6-month saving: ₹{(c.six_month_saving||0).toLocaleString('en-IN')}</p>
                <p className="text-xs text-slate-600">💡 {c.tip}</p>
              </div>
            ))}
          </div>
        </Section>
      )}

      {/* Savings Opportunities Bar Chart */}
      {areasToReduce.length > 0 && (
        <Section title="Where to Cut Back" icon={<span>✂️</span>}>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={areasToReduce} margin={{ top: 5, right: 10, left: 0, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                <XAxis dataKey="category" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip formatter={v => `₹${v.toLocaleString('en-IN')}`} />
                <Legend />
                <Bar dataKey="current"   name="Current"   fill="#ef4444" radius={[4,4,0,0]} />
                <Bar dataKey="suggested" name="Suggested" fill="#10b981" radius={[4,4,0,0]} />
              </BarChart>
            </ResponsiveContainer>
            <div className="space-y-3">
              {areasToReduce.map((a, i) => (
                <div key={i} className="border border-slate-100 rounded-xl p-3 bg-slate-50">
                  <div className="flex items-center justify-between mb-1">
                    <span className="font-medium text-slate-700 capitalize text-sm">{a.category}</span>
                    <span className="text-green-600 font-bold text-sm">Save ₹{(a.saving||0).toLocaleString('en-IN')}</span>
                  </div>
                  <div className="flex gap-3 text-xs text-slate-500 mb-1">
                    <span>₹{(a.current||0).toLocaleString('en-IN')} → ₹{(a.suggested||0).toLocaleString('en-IN')}</span>
                  </div>
                  <p className="text-xs text-slate-600">💡 {a.tip}</p>
                </div>
              ))}
            </div>
          </div>
        </Section>
      )}

      {/* Recommendations */}
      {recommendations.length > 0 && (
        <Section title="AI Recommendations" icon={<Lightbulb className="w-5 h-5 text-yellow-500" />}>
          <ul className="space-y-3">
            {recommendations.map((r, i) => (
              <li key={i} className="flex items-start gap-3">
                <span className="bg-blue-100 text-blue-600 text-xs font-bold px-2 py-0.5 rounded-full shrink-0 mt-0.5">{i + 1}</span>
                <span className="text-slate-600 text-sm">{r}</span>
              </li>
            ))}
          </ul>
        </Section>
      )}

      {/* Step-by-Step Plan */}
      {stepPlan.length > 0 && (
        <Section title="Your Step-by-Step Action Plan" icon={<CalendarCheck className="w-5 h-5 text-green-500" />}>
          <div className="space-y-3">
            {stepPlan.map((step, i) => (
              <div key={i} className="flex items-start gap-3">
                <div className="bg-green-100 text-green-700 text-xs font-bold w-7 h-7 rounded-full flex items-center justify-center shrink-0">
                  {i + 1}
                </div>
                <div className="bg-green-50 border border-green-100 rounded-xl px-4 py-3 flex-1">
                  <p className="text-sm text-slate-700">{step}</p>
                </div>
              </div>
            ))}
          </div>
        </Section>
      )}

      {/* Spending Habits Analysis */}
      {ai.spending_habits_analysis && (
        <Section title="Spending Habits Analysis" icon={<span>📊</span>} className="bg-gradient-to-r from-slate-50 to-blue-50">
          <p className="text-slate-600 text-sm leading-relaxed">{ai.spending_habits_analysis}</p>
          {ai.debt_free_months > 0 && (
            <p className="mt-3 text-sm text-blue-700 font-medium">
              🏦 Estimated debt-free in <strong>{ai.debt_free_months} months</strong> at the recommended repayment rate.
            </p>
          )}
        </Section>
      )}

      {/* 50/30/20 Breakdown */}
      {ai.budget_breakdown && (
        <Section title="50/30/20 Rule Applied to Your Income" icon={<span>⚖️</span>}>
          <div className="grid grid-cols-3 gap-3 mb-3">
            {[
              { label: 'Needs',   pct: ai.budget_breakdown.needs_percentage,   color: 'bg-blue-100 text-blue-700' },
              { label: 'Wants',   pct: ai.budget_breakdown.wants_percentage,   color: 'bg-purple-100 text-purple-700' },
              { label: 'Savings', pct: ai.budget_breakdown.savings_percentage, color: 'bg-green-100 text-green-700' },
            ].map(s => (
              <div key={s.label} className={`${s.color} rounded-xl p-3 text-center`}>
                <p className="text-2xl font-bold">{s.pct}%</p>
                <p className="text-xs font-medium mt-1">{s.label}</p>
              </div>
            ))}
          </div>
          <p className="text-sm text-slate-600">{ai.budget_breakdown.recommended_50_30_20}</p>
        </Section>
      )}

      {/* Mock note */}
      {isMock && (
        <div className="bg-slate-50 border border-slate-200 rounded-xl p-4 text-center">
          <p className="text-xs text-slate-500">
            ℹ️ {ai._note}
          </p>
        </div>
      )}
    </div>
  )
}

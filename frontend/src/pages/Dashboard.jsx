import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import api from '../api/axios'
import toast from 'react-hot-toast'
import { Sparkles, History, AlertCircle, TrendingUp, Target, PiggyBank, Trash2 } from 'lucide-react'

function ScoreBadge({ score }) {
  const color = score >= 75 ? 'bg-green-100 text-green-700' : score >= 50 ? 'bg-yellow-100 text-yellow-700' : 'bg-red-100 text-red-700'
  return <span className={`px-2 py-1 rounded-full text-xs font-bold ${color}`}>{score?.toFixed(0)}/100</span>
}

export default function Dashboard() {
  const navigate = useNavigate()
  const [profile, setProfile] = useState(null)
  const [history, setHistory] = useState([])
  const [generating, setGenerating] = useState(false)
  const [clearing, setClearing] = useState(false)
  const [context, setContext] = useState('')
  const [showConfirm, setShowConfirm] = useState(false)

  useEffect(() => {
    api.get('/profile').then(r => setProfile(r.data)).catch(() => {})
    api.get('/budget/history').then(r => setHistory(r.data)).catch(() => {})
  }, [])

  const generate = async () => {
    if (!profile) { toast.error('Please complete your financial profile first'); navigate('/profile'); return }
    setGenerating(true)
    try {
      const { data } = await api.post('/budget/generate', { additional_context: context })
      toast.success('Budget generated!')
      navigate(`/budget/${data.id}`)
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Generation failed')
    } finally {
      setGenerating(false)
    }
  }

  const clearHistory = async () => {
    setClearing(true)
    try {
      await api.delete('/budget/history')
      setHistory([])
      setShowConfirm(false)
      toast.success('Budget history cleared!')
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Failed to clear history')
    } finally {
      setClearing(false)
    }
  }

  return (
    <div className="max-w-4xl mx-auto px-4 py-8 space-y-6">

      {/* Header stats */}
      {profile && (
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <div className="bg-white rounded-xl p-4 border border-slate-100 shadow-sm flex items-center gap-3">
            <div className="bg-blue-100 text-blue-600 p-2 rounded-lg"><TrendingUp className="w-5 h-5" /></div>
            <div>
              <p className="text-xs text-slate-500">Monthly Income</p>
              <p className="font-bold text-slate-800">₹{profile.monthly_income?.toLocaleString('en-IN')}</p>
            </div>
          </div>
          <div className="bg-white rounded-xl p-4 border border-slate-100 shadow-sm flex items-center gap-3">
            <div className="bg-green-100 text-green-600 p-2 rounded-lg"><PiggyBank className="w-5 h-5" /></div>
            <div>
              <p className="text-xs text-slate-500">Current Savings</p>
              <p className="font-bold text-slate-800">₹{profile.existing_savings?.toLocaleString('en-IN')}</p>
            </div>
          </div>
          <div className="bg-white rounded-xl p-4 border border-slate-100 shadow-sm flex items-center gap-3">
            <div className="bg-purple-100 text-purple-600 p-2 rounded-lg"><Target className="w-5 h-5" /></div>
            <div>
              <p className="text-xs text-slate-500">Financial Goal</p>
              <p className="font-bold text-slate-800 truncate">{profile.financial_goal || 'Not set'}</p>
            </div>
          </div>
        </div>
      )}

      {/* No profile warning */}
      {!profile && (
        <div className="bg-amber-50 border border-amber-200 rounded-xl p-4 flex items-start gap-3">
          <AlertCircle className="w-5 h-5 text-amber-500 mt-0.5 shrink-0" />
          <div>
            <p className="font-medium text-amber-800">Profile not set up</p>
            <p className="text-sm text-amber-700">You need to complete your financial profile before generating a budget.</p>
            <button onClick={() => navigate('/profile')} className="mt-2 text-sm text-amber-700 underline font-medium">Set up profile →</button>
          </div>
        </div>
      )}

      {/* Generate Budget */}
      <div className="bg-white rounded-2xl shadow-sm border border-slate-100 p-6">
        <h2 className="text-lg font-bold text-slate-800 mb-1 flex items-center gap-2">
          <Sparkles className="w-5 h-5 text-blue-500" /> Generate AI Budget Plan
        </h2>
        <p className="text-slate-500 text-sm mb-4">AI will analyze your profile and create a personalized monthly budget.</p>
        <textarea
          value={context} onChange={e => setContext(e.target.value)}
          placeholder="Optional: Add context e.g. 'I want to save more aggressively' or 'Planning a vacation next month'"
          className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none mb-4"
          rows={3}
        />
        <button onClick={generate} disabled={generating}
          className="flex items-center gap-2 bg-blue-600 hover:bg-blue-700 text-white font-semibold px-6 py-2.5 rounded-lg transition disabled:opacity-60">
          <Sparkles className="w-4 h-4" />
          {generating ? 'Generating...' : 'Generate Budget'}
        </button>
        {generating && <p className="text-xs text-slate-500 mt-2">⏳ AI is analyzing your finances... this may take 10–15 seconds.</p>}
      </div>

      {/* History */}
      {history.length > 0 && (
        <div className="bg-white rounded-2xl shadow-sm border border-slate-100 p-6">
          {/* History header with Clear button */}
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-bold text-slate-800 flex items-center gap-2">
              <History className="w-5 h-5 text-slate-500" /> Budget History
              <span className="text-xs font-normal text-slate-400 bg-slate-100 px-2 py-0.5 rounded-full">
                {history.length} {history.length === 1 ? 'record' : 'records'}
              </span>
            </h2>

            {/* Clear History button */}
            {!showConfirm ? (
              <button
                onClick={() => setShowConfirm(true)}
                className="flex items-center gap-1.5 text-sm text-red-500 hover:text-red-600 hover:bg-red-50 px-3 py-1.5 rounded-lg transition font-medium"
              >
                <Trash2 className="w-4 h-4" />
                Clear History
              </button>
            ) : (
              <div className="flex items-center gap-2">
                <span className="text-sm text-slate-600">Delete all {history.length} records?</span>
                <button
                  onClick={clearHistory}
                  disabled={clearing}
                  className="text-sm bg-red-500 hover:bg-red-600 text-white px-3 py-1.5 rounded-lg font-medium transition disabled:opacity-60"
                >
                  {clearing ? 'Clearing...' : 'Yes, Delete'}
                </button>
                <button
                  onClick={() => setShowConfirm(false)}
                  className="text-sm text-slate-500 hover:text-slate-700 px-3 py-1.5 rounded-lg border border-slate-200 transition"
                >
                  Cancel
                </button>
              </div>
            )}
          </div>

          {/* History list */}
          <div className="space-y-2">
            {history.map(b => (
              <div key={b.id} onClick={() => navigate(`/budget/${b.id}`)}
                className="flex items-center justify-between p-3 rounded-lg border border-slate-100 hover:bg-slate-50 cursor-pointer transition">
                <div>
                  <p className="font-medium text-slate-800 text-sm">{b.month_year}</p>
                  <p className="text-xs text-slate-500">{new Date(b.created_at).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })}</p>
                </div>
                <div className="flex items-center gap-3">
                  {b.monthly_savings_target && (
                    <span className="text-xs text-slate-500 hidden sm:block">
                      Save ₹{b.monthly_savings_target?.toLocaleString('en-IN')}/mo
                    </span>
                  )}
                  {b.health_score != null && <ScoreBadge score={b.health_score} />}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

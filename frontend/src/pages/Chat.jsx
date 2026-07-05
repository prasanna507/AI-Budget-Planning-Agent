import React, { useState, useRef, useEffect } from 'react'
import api from '../api/axios'
import { Send, Bot, User, Sparkles } from 'lucide-react'

const SUGGESTIONS = [
  'Give me a budget plan',
  'How much should I save each month?',
  'How can I reach my financial goal faster?',
  'How do I build an emergency fund?',
  'How can I pay off my debt faster?',
]

/** Render markdown-like text to styled JSX */
function RenderText({ text }) {
  if (!text) return null

  const lines = text.split('\n')

  return (
    <div className="space-y-1">
      {lines.map((line, i) => {
        // Empty line → spacer
        if (!line.trim()) return <div key={i} className="h-1" />

        // **bold** heading lines
        const boldHeading = line.match(/^\*\*(.*?)\*\*$/)
        if (boldHeading)
          return <p key={i} className="font-semibold text-slate-800 mt-2">{boldHeading[1]}</p>

        // Bullet point
        if (line.startsWith('• ') || line.startsWith('* ')) {
          const content = line.slice(2)
          return (
            <div key={i} className="flex items-start gap-2">
              <span className="text-blue-500 mt-0.5 shrink-0">•</span>
              <span>{renderInlineBold(content)}</span>
            </div>
          )
        }

        // Numbered list
        const numMatch = line.match(/^(\d+[️⃣]?\s?)(.+)/)
        if (numMatch)
          return <div key={i} className="flex items-start gap-2">
            <span className="text-blue-600 font-bold shrink-0">{numMatch[1]}</span>
            <span>{renderInlineBold(numMatch[2])}</span>
          </div>

        // Normal line
        return <p key={i}>{renderInlineBold(line)}</p>
      })}
    </div>
  )
}

function renderInlineBold(text) {
  const parts = text.split(/\*\*(.*?)\*\*/)
  return parts.map((part, i) =>
    i % 2 === 1
      ? <strong key={i} className="font-semibold text-slate-800">{part}</strong>
      : <span key={i}>{part}</span>
  )
}

function Message({ msg }) {
  const isBot = msg.role === 'bot'
  return (
    <div className={`flex gap-3 ${isBot ? '' : 'flex-row-reverse'}`}>
      <div className={`w-8 h-8 rounded-full flex items-center justify-center shrink-0 ${
        isBot ? 'bg-blue-100 text-blue-600' : 'bg-slate-200 text-slate-600'
      }`}>
        {isBot ? <Bot className="w-4 h-4" /> : <User className="w-4 h-4" />}
      </div>
      <div className={`max-w-[80%] rounded-2xl px-4 py-3 text-sm leading-relaxed ${
        isBot
          ? 'bg-white border border-slate-100 text-slate-700 shadow-sm'
          : 'bg-blue-600 text-white'
      }`}>
        {isBot ? <RenderText text={msg.text} /> : msg.text}
      </div>
    </div>
  )
}

export default function Chat() {
  const [messages, setMessages] = useState([
    {
      role: 'bot',
      text: '👋 Hi! I\'m BudgetAI, your personal financial advisor.\n\nAsk me anything about budgeting, saving, debt, or investing. I\'m here to help! 💰',
    },
  ])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [aiSource, setAiSource] = useState(null)
  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  // Check AI source on load
  useEffect(() => {
    api.get('/chat/status').then(r => setAiSource(r.data.active)).catch(() => setAiSource('offline'))
  }, [])

  const sendMessage = async (text) => {
    const userMsg = (text || input).trim()
    if (!userMsg) return

    setMessages(prev => [...prev, { role: 'user', text: userMsg }])
    setInput('')
    setLoading(true)

    try {
      const { data } = await api.post('/chat', { message: userMsg })
      setMessages(prev => [...prev, { role: 'bot', text: data.reply }])
      setAiSource(data.source)
    } catch (err) {
      setMessages(prev => [...prev, {
        role: 'bot',
        text: '⚠️ Sorry, I could not get a response right now. Please try again in a moment.',
      }])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-3xl mx-auto px-4 py-6 flex flex-col" style={{ height: 'calc(100vh - 64px)' }}>

      {/* Header */}
      <div className="bg-white rounded-2xl border border-slate-100 shadow-sm p-4 mb-4 flex items-center gap-3">
        <div className="bg-blue-600 text-white p-2 rounded-xl">
          <Sparkles className="w-5 h-5" />
        </div>
        <div>
          <h1 className="font-bold text-slate-800">AI Financial Advisor Chat</h1>
          <p className="text-xs text-slate-500">Ask anything about budgeting, saving, debt & investing</p>
        </div>
        <span className="ml-auto flex items-center gap-1 text-xs text-green-600 font-medium">
          <span className="w-2 h-2 bg-green-500 rounded-full animate-pulse" /> Online
        </span>
        {aiSource && (
          <span className={`ml-2 text-xs px-2 py-1 rounded-full font-medium ${
            aiSource === 'ollama'  ? 'bg-purple-100 text-purple-700' :
            aiSource === 'gemini' ? 'bg-blue-100 text-blue-700' :
            'bg-slate-100 text-slate-500'
          }`}>
            {aiSource === 'ollama' ? '🦙 Ollama' : aiSource === 'gemini' ? '✨ Gemini' : '🔧 Offline'}
          </span>
        )}
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto space-y-4 mb-4 pr-1">
        {messages.map((m, i) => <Message key={i} msg={m} />)}
        {loading && (
          <div className="flex gap-3">
            <div className="w-8 h-8 rounded-full bg-blue-100 text-blue-600 flex items-center justify-center shrink-0">
              <Bot className="w-4 h-4" />
            </div>
            <div className="bg-white border border-slate-100 rounded-2xl px-4 py-3 shadow-sm">
              <div className="flex gap-1 items-center h-5">
                {[0, 150, 300].map(d => (
                  <span key={d} className="w-2 h-2 bg-slate-400 rounded-full animate-bounce"
                    style={{ animationDelay: `${d}ms` }} />
                ))}
              </div>
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Suggestions — show only at start */}
      {messages.length <= 1 && (
        <div className="flex flex-wrap gap-2 mb-3">
          {SUGGESTIONS.map((s, i) => (
            <button key={i} onClick={() => sendMessage(s)}
              className="text-xs bg-blue-50 text-blue-600 border border-blue-100 px-3 py-1.5 rounded-full hover:bg-blue-100 transition">
              {s}
            </button>
          ))}
        </div>
      )}

      {/* Input */}
      <div className="flex gap-2 bg-white border border-slate-200 rounded-2xl p-2 shadow-sm">
        <input
          type="text"
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && !e.shiftKey && sendMessage()}
          placeholder="Ask me about your budget, savings, debt..."
          className="flex-1 px-3 py-2 text-sm focus:outline-none bg-transparent"
          disabled={loading}
        />
        <button
          onClick={() => sendMessage()}
          disabled={loading || !input.trim()}
          className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-xl transition disabled:opacity-50 flex items-center gap-1.5 text-sm font-medium"
        >
          <Send className="w-4 h-4" />
        </button>
      </div>
    </div>
  )
}

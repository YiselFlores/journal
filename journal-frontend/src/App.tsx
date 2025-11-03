import { useEffect, useState } from 'react'
import { generateEntry, health, type GenerateRequest } from './api'
import ResultCard from './components/ResultCard'

interface GenerateResponse {
  affirmation: string
  prompts: { title: string; text: string }[]
  minute_practice: string
  angel_number: { number: string; meaning: string; why_this_fits: string }
  tags: string[]
}

const MOOD_SUGGESTIONS = ['stressed','anxious','sad','lonely','tired','meh','calm','grateful','happy','proud']
const VIBE_SUGGESTIONS = ['Minimal','Soft-girl', 'Thoughtful','Cozy','Energetic']

export default function App() {
  const [form, setForm] = useState<GenerateRequest>({ mood: '', context: '', vibe: '', temperature: 0.8 })
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<GenerateResponse | null>(null)
  const [status, setStatus] = useState<string>('')
  const [error, setError] = useState<string>('')

  useEffect(() => {
    health()
      .then((h) => setStatus(h?.model ? `API: ${h.model}` : 'API OK'))
      .catch(() => setStatus('API offline'))
  }, [])

  const onSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault()
    setLoading(true)
    setResult(null)
    setError('')

    const mood = (form.mood || '').trim()
    if (!mood) {
      setLoading(false)
      setError('Please enter a mood (e.g., stressed, happy).')
      return
    }

    try {
      
      const payload = { ...form, seed: Date.now() & 0xffff }
      const data = (await generateEntry(payload)) as GenerateResponse
      if (!data || !data.affirmation) {
        setError('00 but response was empty or malformed. Check Network  Response.')
      } else {
        setResult(data)
      }
    } catch (e: any) {
      setError(e?.message || 'Failed to generate')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="container">
      <div className="hstack" style={{ justifyContent: 'space-between', marginBottom: 12 }}>
        <div className="heading">🪄 Journal Prompter</div>
        <span className="subtle">{status}</span>
      </div>

      <div className="card">
        <form className="row" onSubmit={onSubmit}>
          <div>
            <label htmlFor="mood">Mood</label>
            <input
              id="mood"
              list="mood-suggestions"
              placeholder="Type any mood (e.g., stressed)"
              value={form.mood}
              onChange={(e) => setForm((f) => ({ ...f, mood: e.target.value }))}
            />
            <datalist id="mood-suggestions">
              {MOOD_SUGGESTIONS.map((m) => (
                <option key={m} value={m} />
              ))}
            </datalist>
          </div>

          <div>
            <label htmlFor="context">Context (optional)</label>
            <textarea
              id="context"
              rows={4}
              placeholder="What happened today?"
              value={form.context}
              onChange={(e) => setForm((f) => ({ ...f, context: e.target.value }))}
            />
          </div>

          <div>
            <label htmlFor="vibe">Vibe (optional)</label>
            <input
              id="vibe"
              list="vibe-suggestions"
              placeholder="Type any vibe (e.g., Soft-girl)"
              value={form.vibe}
              onChange={(e) => setForm((f) => ({ ...f, vibe: e.target.value }))}
            />
            <datalist id="vibe-suggestions">
              {VIBE_SUGGESTIONS.map((v) => (
                <option key={v} value={v} />
              ))}
            </datalist>
          </div>

          <div className="hstack" style={{ justifyContent: 'space-between' }}>
            
            <button type="submit" disabled={loading}>{loading ? 'Generating…' : 'Generate ✨'}</button>
          </div>
        </form>
      </div>

      {error && (
        <div className="card" style={{ marginTop: 12, borderColor: '#5c2a2a' }}>
          <b>Issue:</b> {error}
        </div>
      )}

      <ResultCard data={result} />
    </div>
  )
}
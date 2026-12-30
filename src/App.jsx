import { useEffect, useState } from 'react'

const API = 'https://studytrack-backend-6zb8.onrender.com/items'
const AI = 'https://studytrack-backend-6zb8.onrender.com/extract'

const css = `
body{margin:0;background:#f1ecfb;color:#35274f;font-family:system-ui}
main{max-width:520px;margin:auto;padding:24px}
textarea,input{box-sizing:border-box;width:100%;padding:10px;margin:6px 0;border:2px solid #ddd3f2;border-radius:12px;font:inherit;background:#fff;color:#35274f}
button{padding:10px 18px;margin:6px 0;border:0;border-radius:20px;background:#6c4bc4;color:#fff;cursor:pointer}
.card{background:#fff;border-radius:16px;padding:12px;margin:10px 0}
`

function findDate(text) {
  const a = text.match(/(\d{1,2})\/(\d{1,2})\/(\d{4})/)
  if (a) return `${a[3]}-${a[2].padStart(2, '0')}-${a[1].padStart(2, '0')}`
  const months = ['jan','feb','mar','apr','may','jun','jul','aug','sep','oct','nov','dec']
  const b = text.match(/(\d{1,2})\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+(\d{4})/i)
  if (!b) return ''
  const m = String(months.indexOf(b[2].toLowerCase()) + 1).padStart(2, '0')
  return `${b[3]}-${m}-${b[1].padStart(2, '0')}`
}

export default function App() {
  const [note, setNote] = useState('')
  const [name, setName] = useState('')
  const [date, setDate] = useState('')
  const [items, setItems] = useState([])
  const [status, setStatus] = useState('')

  const load = () =>
    fetch(API).then((r) => r.json()).then(setItems)
      .catch(() => alert('Backend is not running'))

  useEffect(() => { load() }, [])

  const find = async () => {
    setStatus('AI is reading...')
    try {
      const r = await fetch(AI, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: note }),
      })
      if (!r.ok) throw new Error('AI failed')
      const data = await r.json()
      setName(data.name)
      setDate(data.date)
      setStatus('Found by AI. Please check before saving.')
    } catch {
      setName(note.split(/ on | by |\.|\n/)[0])
      setDate(findDate(note))
      setStatus('AI is not available, used simple search.')
    }
  }
  const save = async () => {
    if (!name || !date) return alert('Add name and date')
    await fetch(API, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, date }),
    })
    load()
  }
  const remove = async (id) => {
    await fetch(`${API}/${id}`, { method: 'DELETE' })
    load()
  }

  return (
    <main>
      <style>{css}</style>
      <h1>StudyTrack</h1>
      <textarea rows="4" placeholder="Paste a notice" value={note} onChange={(e) => setNote(e.target.value)} />
      <button onClick={find}>Find details</button>
      <p>{status}</p>
      <input placeholder="Event name" value={name} onChange={(e) => setName(e.target.value)} />
      <input type="date" value={date} onChange={(e) => setDate(e.target.value)} />
      <button onClick={save}>Save deadline</button>
      <h2>Coming up</h2>
      {items.map((it) => (
        <div className="card" key={it.id}>
          <b>{it.name}</b> — {it.date}{' '}
          <button onClick={() => remove(it.id)}>Remove</button>
        </div>
      ))}
    </main>
  )
}

import { useEffect, useState } from 'react'
import './App.css'
import { fetchRaces, type Race } from './api'

function App() {
  const [races, setRaces] = useState<Race[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchRaces()
      .then((data) => setRaces(data))
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }, [])

  return (
    <div className="container">
      <h1>TurfRace</h1>
      {loading && <p>Chargement...</p>}
      {error && <p style={{ color: 'red' }}>{error}</p>}
      {!loading && !error && (
        <ul>
          {races.map((race) => (
            <li key={race.id}>
              <strong>{race.name}</strong> - {new Date(race.date).toLocaleString()}
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}

export default App

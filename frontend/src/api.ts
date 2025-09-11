export type Race = {
  id: number
  name: string
  date: string
}

const API_BASE_URL = import.meta.env.VITE_API_URL || "/api"

export async function fetchRaces(): Promise<Race[]> {
  const response = await fetch(`${API_BASE_URL}/races`)
  if (!response.ok) {
    throw new Error(`Erreur API ${response.status}`)
  }
  return response.json()
}


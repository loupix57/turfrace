import { useEffect, useState } from 'react'
import './App.css'
import './theme.css'
import { Box, Button, Card, Flex, Heading, IconButton, Inset, ScrollArea, Separator, Text, SegmentedControl, Link as RadixLink } from '@radix-ui/themes'
import { ReloadIcon } from '@radix-ui/react-icons'
import horseSvg from './assets/horse.svg'
import JockeyHorseIcon from './components/JockeyHorseIcon'
import { Link } from 'react-router-dom'
import { fetchRaces, type Race } from './api'

function App() {
  const [races, setRaces] = useState<Race[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const loadRaces = () => {
    setLoading(true)
    setError(null)
    fetchRaces()
      .then((data) => setRaces(data))
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    loadRaces()
  }, [])

  return (
    <Box className="container">
      <header className="header">
        <div className="brand">
          <img src={horseSvg} alt="Horse" width={28} height={28} />
          <span className="brand-title">TurfRace</span>
          <span className="tag">PMU style</span>
        </div>
        <Flex gap="3" align="center">
          <IconButton variant="soft" color="grass" onClick={loadRaces} aria-label="Rafraichir">
            <ReloadIcon />
          </IconButton>
          <Button className="pmu">Nouvelle course</Button>
          <RadixLink asChild>
            <Link to="/examples">Exemples</Link>
          </RadixLink>
        </Flex>
      </header>
      <Separator size="4" />
      <Box py="3">
        <Flex gap="3" align="center" mb="3">
          <Text size="2">Casaque:</Text>
          <SegmentedControl defaultValue="solid">
            <SegmentedControl.Item value="solid">Plein</SegmentedControl.Item>
            <SegmentedControl.Item value="stripe">Rayé</SegmentedControl.Item>
            <SegmentedControl.Item value="band">Bande</SegmentedControl.Item>
            <SegmentedControl.Item value="sash">Echarpe</SegmentedControl.Item>
            <SegmentedControl.Item value="polka">Pois</SegmentedControl.Item>
            <SegmentedControl.Item value="star">Etoiles</SegmentedControl.Item>
            <SegmentedControl.Item value="check">Damier</SegmentedControl.Item>
          </SegmentedControl>
          <JockeyHorseIcon width={96} height={60} jerseyColor="#0abf53" jerseySecondaryColor="#ffd400" capColor="#ffd400" />
        </Flex>
        {loading && <Text>Chargement...</Text>}
        {error && <Text color="red">{error}</Text>}
        {!loading && !error && (
          <ScrollArea type="hover" style={{ height: 420 }}>
            <Flex direction="column" gap="3">
              {races.map((race) => (
                <Card key={race.id}>
                  <Flex gap="3" align="center" justify="between">
                    <Flex gap="3" align="center">
                      <Inset side="left" pr="3">
                        <img src={horseSvg} width={32} height={32} alt="icon" />
                      </Inset>
                      <div>
                        <Heading size="3">{race.name}</Heading>
                        <Text size="2" color="gray">{new Date(race.date).toLocaleString()}</Text>
                      </div>
                    </Flex>
                    <Button variant="soft" color="grass">Détails</Button>
                  </Flex>
                </Card>
              ))}
            </Flex>
          </ScrollArea>
        )}
      </Box>
    </Box>
  )
}

export default App

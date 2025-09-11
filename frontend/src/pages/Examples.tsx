import { Box, Card, Flex, Grid, Heading, SegmentedControl, Separator, Text } from '@radix-ui/themes'
import { useState } from 'react'
import JockeyHorseIcon from '../components/JockeyHorseIcon'

type Pattern = 'solid' | 'stripe' | 'band' | 'sash' | 'polka' | 'star' | 'check'

export default function ExamplesPage() {
  const [pattern, setPattern] = useState<Pattern>('solid')

  return (
    <Box className="container">
      <Heading mb="2">Exemples de casaques</Heading>
      <Text size="2" color="gray">Choisis un motif pour prévisualiser des combinaisons.</Text>
      <Separator my="3" size="4" />

      <Flex align="center" gap="3" mb="4">
        <Text size="2">Motif</Text>
        <SegmentedControl value={pattern} onValueChange={(v) => setPattern(v as Pattern)}>
          <SegmentedControl.Item value="solid">Plein</SegmentedControl.Item>
          <SegmentedControl.Item value="stripe">Rayé</SegmentedControl.Item>
          <SegmentedControl.Item value="band">Bande</SegmentedControl.Item>
          <SegmentedControl.Item value="sash">Echarpe</SegmentedControl.Item>
          <SegmentedControl.Item value="polka">Pois</SegmentedControl.Item>
          <SegmentedControl.Item value="star">Etoiles</SegmentedControl.Item>
          <SegmentedControl.Item value="check">Damier</SegmentedControl.Item>
        </SegmentedControl>
      </Flex>

      <Grid columns={{ initial: '1', sm: '2', md: '3' }} gap="3">
        {[
          { jersey: '#0abf53', sec: '#ffd400', cap: '#ffd400' },
          { jersey: '#0057b8', sec: '#ffffff', cap: '#0057b8' },
          { jersey: '#e10600', sec: '#ffffff', cap: '#000000' },
          { jersey: '#111111', sec: '#ffffff', cap: '#ffd400' },
          { jersey: '#7f2aff', sec: '#ffffff', cap: '#7f2aff' },
          { jersey: '#ff7a00', sec: '#111111', cap: '#ff7a00' }
        ].map((cfg, idx) => (
          <Card key={idx}>
            <Flex align="center" justify="between">
              <JockeyHorseIcon
                width={120}
                height={75}
                jerseyColor={cfg.jersey}
                jerseySecondaryColor={cfg.sec}
                capColor={cfg.cap}
                pattern={pattern}
              />
              <Text size="2" color="gray">{cfg.jersey.toUpperCase()}</Text>
            </Flex>
          </Card>
        ))}
      </Grid>
    </Box>
  )
}


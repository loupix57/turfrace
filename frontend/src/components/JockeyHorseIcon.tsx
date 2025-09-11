import React from 'react'

export type JockeyHorseIconProps = {
  width?: number
  height?: number
  bodyColor?: string
  maneTailColor?: string
  saddleColor?: string
  jerseyColor?: string
  jerseySecondaryColor?: string
  capColor?: string
  strokeColor?: string
  pattern?: 'solid' | 'stripe' | 'band' | 'sash' | 'polka' | 'star' | 'check'
  className?: string
  title?: string
}

/**
 * Icône stylisée cheval + jockey.
 * Les couleurs du maillot/casque sont personnalisables pour représenter les casaques.
 */
export function JockeyHorseIcon({
  width = 64,
  height = 40,
  bodyColor = '#3a3a3a',
  maneTailColor = '#1f1f1f',
  saddleColor = '#0abf53',
  jerseyColor = '#0057b8',
  jerseySecondaryColor = '#ffffff',
  capColor = '#ffd400',
  strokeColor = 'transparent',
  pattern = 'solid',
  className,
  title = 'Jockey on Horse'
}: JockeyHorseIconProps) {
  const patternId = React.useId()

  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      viewBox="0 0 128 80"
      width={width}
      height={height}
      className={className}
      aria-label={title}
      role="img"
    >
      <title>{title}</title>

      <defs>
        {pattern === 'stripe' && (
          <pattern id={patternId} width="8" height="8" patternUnits="userSpaceOnUse">
            <rect width="8" height="8" fill={jerseyColor} />
            <rect x="0" y="0" width="8" height="4" fill={jerseySecondaryColor} />
          </pattern>
        )}
        {pattern === 'band' && (
          <pattern id={patternId} width="16" height="16" patternUnits="userSpaceOnUse">
            <rect width="16" height="16" fill={jerseyColor} />
            <rect x="0" y="6" width="16" height="4" fill={jerseySecondaryColor} />
          </pattern>
        )}
        {pattern === 'sash' && (
          <pattern id={patternId} width="24" height="24" patternUnits="userSpaceOnUse" patternTransform="rotate(35)">
            <rect width="24" height="24" fill={jerseyColor} />
            <rect x="0" y="10" width="24" height="4" fill={jerseySecondaryColor} />
          </pattern>
        )}
        {pattern === 'polka' && (
          <pattern id={patternId} width="12" height="12" patternUnits="userSpaceOnUse">
            <rect width="12" height="12" fill={jerseyColor} />
            <circle cx="6" cy="6" r="2.5" fill={jerseySecondaryColor} />
          </pattern>
        )}
        {pattern === 'star' && (
          <pattern id={patternId} width="16" height="16" patternUnits="userSpaceOnUse">
            <rect width="16" height="16" fill={jerseyColor} />
            <path d="M8 2l1.5 3.8 4 .3-3.1 2.6.9 3.9L8 10.8 4.7 12.6l.9-3.9L2.5 6.1l4-.3L8 2z" fill={jerseySecondaryColor} />
          </pattern>
        )}
        {pattern === 'check' && (
          <pattern id={patternId} width="12" height="12" patternUnits="userSpaceOnUse">
            <rect width="12" height="12" fill={jerseyColor} />
            <rect width="6" height="6" fill={jerseySecondaryColor} />
            <rect x="6" y="6" width="6" height="6" fill={jerseySecondaryColor} />
          </pattern>
        )}
      </defs>

      {/* Cheval */}
      <g>
        <path
          d="M103 38c4 8 4 18-2 24-4 4-10 6-16 6H65l-6 14H43l4-18-13-12-13 6-4-10 14-6 9 4 12-6 6-14-10-6 2-6 18 4 13 13 12 7z"
          fill={bodyColor}
          stroke={strokeColor}
        />
        {/* crinière et queue */}
        <path d="M88 28l6 6 9 4" fill="none" stroke={maneTailColor} strokeWidth="3" />
        <path d="M48 66l-5 10" fill="none" stroke={maneTailColor} strokeWidth="3" />
      </g>

      {/* Selle */}
      <ellipse cx="70" cy="52" rx="10" ry="6" fill={saddleColor} />

      {/* Jockey - buste/maillot */}
      <g>
        <path
          d="M72 28c4 0 8 3 9 7l3 10-12 6-10-8 2-7c1-4 4-8 8-8z"
          fill={pattern === 'solid' ? jerseyColor : `url(#${patternId})`}
          stroke={strokeColor}
        />
        {/* Manches */}
        <path d="M82 45l10 4" stroke={jerseySecondaryColor} strokeWidth="3" />
        <path d="M64 42l-8 6" stroke={jerseySecondaryColor} strokeWidth="3" />
      </g>

      {/* Casque */}
      <g>
        <circle cx="83" cy="30" r="5" fill={capColor} />
        <path d="M78 30h10" stroke={maneTailColor} strokeWidth="2" />
      </g>
    </svg>
  )
}

export default JockeyHorseIcon


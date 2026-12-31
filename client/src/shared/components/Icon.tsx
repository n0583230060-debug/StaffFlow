// The icons of the approved design. The drawings are a copy of docs/design/icons.json.
import icons from './icons.json'

export type IconName = keyof typeof icons.paths

interface IconProps {
  name: IconName
  size?: number
}

/** Decorative: the text or the label next to it says what it means. */
export function Icon({ name, size = icons.defaultSize }: IconProps) {
  const { viewBox, fill, stroke, strokeWidth, strokeLinecap, strokeLinejoin } = icons.svg
  return (
    <svg
      width={size}
      height={size}
      viewBox={viewBox}
      fill={fill}
      stroke={stroke}
      strokeWidth={strokeWidth}
      strokeLinecap={strokeLinecap as 'round'}
      strokeLinejoin={strokeLinejoin as 'round'}
      aria-hidden="true"
      focusable="false"
      style={{ flex: 'none' }}
    >
      <path d={icons.paths[name]} />
    </svg>
  )
}

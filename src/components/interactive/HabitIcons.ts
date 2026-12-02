/**
 * The objects in the habit counter's pile, as small SVG images used as CSS backgrounds (hundreds of them render
 * cheaply that way). Drawn to read at about 12 to 30 pixels: a beer can, a cigarette with its filter and ember,
 * a slim disposable vape, a dip tin seen from above, and a nicotine pouch.
 */
import type { HabitKind } from "@/lib/habitOdds";

const svg = (w: number, h: number, body: string) =>
  `url("data:image/svg+xml,${encodeURIComponent(`<svg xmlns='http://www.w3.org/2000/svg' width='${w}' height='${h}' viewBox='0 0 ${w} ${h}'>${body}</svg>`)}")`;

/* OralCheck palette: teal #0d7377 (dark #095458, light #14a8ae), coral #e8634a, cream #f4f1ea, ink #14201f. */
export const ICON: Record<HabitKind, { w: number; h: number; bg: string }> = {
  drinks: {
    w: 13, h: 22,
    bg: svg(13, 22, `
      <defs><linearGradient id='c' x1='0' x2='1'><stop offset='0' stop-color='#095458'/><stop offset='.45' stop-color='#14a8ae'/><stop offset='1' stop-color='#084a4d'/></linearGradient>
      <linearGradient id='t' x1='0' x2='1'><stop offset='0' stop-color='#9fb3b3'/><stop offset='.5' stop-color='#eef2f1'/><stop offset='1' stop-color='#8fa3a3'/></linearGradient></defs>
      <rect x='1' y='2.5' width='11' height='18' rx='2.2' fill='url(#c)'/>
      <rect x='1.6' y='1' width='9.8' height='3' rx='1.4' fill='url(#t)'/>
      <rect x='1.6' y='18.6' width='9.8' height='2.4' rx='1.1' fill='url(#t)'/>
      <rect x='1' y='8.5' width='11' height='5.5' fill='#f4f1ea'/>
      <rect x='1' y='10.4' width='11' height='1.6' fill='#e8634a'/>`),
  },
  cigs: {
    w: 30, h: 7,
    bg: svg(30, 7, `
      <rect x='0.5' y='1' width='21' height='5' rx='1.2' fill='#f4f1ea' stroke='#9fb3b3' stroke-width='.6'/>
      <rect x='21' y='1' width='8.5' height='5' rx='1.2' fill='#e8634a'/>
      <path d='M22 2.2h7M22 3.5h7M22 4.8h7' stroke='#c84d35' stroke-width='.35' opacity='.7'/>
      <rect x='0.5' y='1' width='2.6' height='5' rx='1' fill='#3f5453'/>
      <rect x='0.5' y='1.6' width='1.3' height='3.8' rx='.6' fill='#e8634a'/>`),
  },
  vapes: {
    w: 11, h: 26,
    bg: svg(11, 26, `
      <defs><linearGradient id='v' x1='0' x2='1'><stop offset='0' stop-color='#084a4d'/><stop offset='.5' stop-color='#0d7377'/><stop offset='1' stop-color='#073f42'/></linearGradient></defs>
      <rect x='3' y='0.5' width='5' height='5' rx='1.6' fill='#14201f'/>
      <rect x='1' y='4.5' width='9' height='21' rx='3' fill='url(#v)'/>
      <rect x='2.4' y='7' width='1.4' height='10' rx='.7' fill='#ffffff' opacity='.25'/>
      <circle cx='5.5' cy='22' r='1.1' fill='#e8634a'/>`),
  },
  dip: {
    w: 20, h: 20,
    bg: svg(20, 20, `
      <defs><radialGradient id='d' cx='.4' cy='.35' r='.7'><stop offset='0' stop-color='#14a8ae'/><stop offset='1' stop-color='#095458'/></radialGradient></defs>
      <circle cx='10' cy='10' r='9.3' fill='#073f42'/>
      <circle cx='10' cy='10' r='8' fill='url(#d)'/>
      <circle cx='10' cy='10' r='5.2' fill='none' stroke='#f4f1ea' stroke-width='1'/>
      <circle cx='10' cy='10' r='2' fill='#e8634a'/>`),
  },
  pouches: {
    w: 16, h: 11,
    bg: svg(16, 11, `
      <defs><radialGradient id='p' cx='.4' cy='.35' r='.8'><stop offset='0' stop-color='#ffffff'/><stop offset='1' stop-color='#e6efee'/></radialGradient></defs>
      <rect x='0.6' y='0.8' width='14.8' height='9.4' rx='3.4' fill='url(#p)' stroke='#0d7377' stroke-width='.9'/>
      <path d='M2.4 2.6 L13.6 2.6' stroke='#14a8ae' stroke-width='.6' stroke-dasharray='.8 .8'/>
      <path d='M2.4 8.4 L13.6 8.4' stroke='#14a8ae' stroke-width='.6' stroke-dasharray='.8 .8'/>`),
  },
};

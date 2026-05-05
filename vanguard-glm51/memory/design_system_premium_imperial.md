---
name: Design System Imperial
description: Sistema de design premium — cores, tipografia, componentes, efeitos — optimizado GLM-5.1
type: reference
originSessionId: f65b6ee6-7187-4c49-af68-c56676c11013
---
## Paleta
- Gold: #FFD700 / #FFFACD / #DAA520
- Navy: #010610 / #030818 / #0a1628
- Text: #8899aa / #c0ccdd / #FFFFFF

## Tipografia
- Títulos: Playfair Display (700/900)
- Subtítulos: Cormorant Garamond (500)
- Assinatura: Pinyon Script
- Body: Inter (300-900)
- Heading: Merriweather (300/700)

## Componentes CSS
| Classe | Descrição |
|--------|-----------|
| glass-card | blur 20px, border gold 12% |
| glass-card-premium | blur 30px, shimmer, border gold 20% |
| rainbow-glass | border gradiente rotativo (@property) |
| btn-gold | gradiente gold, shimmer sweep, shadow |
| btn-outline | border gold, hover fill |

## Animações CSS
- cardShimmer (8s), ringPulse (8s), auroraDrift (12-18s)
- morphFloat (18-25s), glitch1/2, tickerScroll (40s)
- rainbowRotate (4s), chamberSweep (5s)

## Framer Motion Variants
- fadeUp: opacity 0→1, y 40→0, 0.7s
- scaleIn: opacity 0→1, scale 0.85→1, 0.6s
- stagger: staggerChildren 0.12

## Regras
- Performance: < 120KB JS, < 10KB CSS, Lighthouse 95+
- Shadows: gold glow rgba(255,215,0,0.3)
- Luxury = subtlety. Menos é mais. Sem "circo".
- Copiar literal primeiro, depois incrementos coerentes.

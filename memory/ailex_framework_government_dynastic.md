---
name: AILEX Framework — Government, Diplomatic & Dynastic
description: Design patterns de portais governamentais, sites diplomáticos, ordens dinásticas e heraldica — permanente
type: reference
originSessionId: f65b6ee6-7187-4c49-af68-c56676c11013
---
# AILEX FRAMEWORK — GOVERNMENT, DIPLOMATIC & DYNASTIC v2.0

Pesquisa: Maio 2026 | 38 sites analisados, 19 com dados completos | Permanente

---

## 0. COMPARATIVE TECHNOLOGY STACK — ALL 19 ANALYZED SITES

| Site | Category | CMS/Framework | Typography | Primary Font | Coat of Arms | Languages | Theme Color |
|------|----------|---------------|------------|--------------|-------------|-----------|-------------|
| **orderofmalta.int** | Sovereign Military | WordPress + WPML | Google Fonts | Asap | PNG shield | 5 (EN/IT/FR/DE/ES) | Red/White |
| **royal.uk** | British Royal | Drupal 10 (kpp theme) | Google Fonts | Raleway | SVG `crest-blue.svg` | 1 (EN) | Blue/Gold |
| **legiondhonneur.fr** | European Order | Custom (gclh theme) | Google Fonts | EB Garamond + Montserrat | N/A | 1 (FR) | Gold/Red |
| **monarchy.be** | European Royal | Splash page | N/A | N/A | N/A | 4 (NL/FR/DE/EN) | N/A |
| **kongehuset.dk** | European Royal | Custom | Google Fonts | Lora + Poppins | SVG + crown SVG | 2 (DK/EN) | Red/Gold |
| **koninklijkhuis.nl** | European Royal | Next.js | Custom | System | SVG favicon/logo | 2 (NL/EN) | Orange #f36c21 |
| **quirinale.it** | European Republic | Custom | N/A | N/A | N/A | 1 (IT) | Italian tricolor |
| **kungahuset.se** | European Royal | SiteVision CMS | Modular (20+ CSS) | System | `safari-pinned-tab.svg` | 2 (SV/EN) | White #ffffff |
| **rhc.jo** | Non-European Royal | Custom (Bootstrap) | FontAwesome | Custom | SVG `logo-v1.svg` | 2 (AR/EN RTL) | Red/Green/Black |
| **presidentti.fi** | European Republic | WordPress (custom theme) | Google Fonts | System | SVG `logo-1.svg` | 3 (FI/SV/EN) | Blue/White |
| **casareal.es** | European Royal | Microsoft SharePoint | Custom CSS bundle | Custom | PNG (3 responsive) | 7 (ES/EN/CAT/EUS/GAL/VAL + more) | Muted gold #958e6e |
| **my.gov.sa** | Government Portal | IBM WebSphere Portal | DGA theme | Custom | SVG `ds-nd-logo-ar.svg` | 2 (AR/EN RTL) | Green/White |
| **spa.gov.sa** | Government Media | Next.js | Next.js CSS | Custom | N/A | 1 (AR) | Green |
| **vatican.va** | Papal | Adobe AEM | Custom | Custom | N/A | Multiple | White/Gold |
| **kunaicho.go.jp** | Non-European Royal | Custom | Custom CSS | Japanese serif | PNG | 1 (JA) | Imperial colors |
| **imperialhouse.ru** | Dynastic Exile | Traditional HTML | GIF navigation | serif | N/A | 2 (RU/EN) | Yellow #FFD700 |
| **almanachdegotha.org** | Reference | Trellix Site Builder | Basic | serif | Wikipedia SVGs | 1 (EN) | Classic |
| **holysepulchre.net** | Religious Order | Basic HTML | Custom CSS | serif | N/A | 1 (EN) | Liturgical |
| **kongehuset.dk** | European Royal | Custom | Google Fonts | Lora + Poppins | SVG coat of arms | 2 (DK/EN) | Red |

---

## 0.5 COMPARATIVE TECHNIQUE MATRIX

### SVG Heraldry Adoption
| Site | SVG Logo | SVG Coat of Arms | SVG Social Icons | SVG Decorative |
|------|----------|-----------------|-----------------|----------------|
| royal.uk | Yes | Yes (`crest-blue.svg`) | No | No |
| kongehuset.dk | Yes | Yes (`kongevaabenet-sh-til-hjemmeside-003.svg`) | No | No |
| koninklijkhuis.nl | Yes (favicon) | Yes | Yes | Yes |
| kungahuset.se | Yes (favicon) | Yes (safari-pinned-tab) | No | No |
| rhc.jo | Yes (`logo-v1.svg`) | No | Yes | Yes (quote marks) |
| casareal.es | No (PNG) | No (PNG x3 responsive) | No | No |
| my.gov.sa | Yes (`ds-nd-logo-ar.svg`) | No | No | Yes (13 category icons) |
| presidentti.fi | Yes (`logo-1.svg`) | No | No | No |

### Image Optimization Formats
| Site | WebP | Responsive Srcset | Lazy Loading | CDN |
|------|------|-------------------|--------------|-----|
| royal.uk | Yes | Yes (Drupal image styles) | Yes | Yes |
| kongehuset.dk | Yes | Yes | Yes | Yes |
| rhc.jo | Yes | Partial | Partial | Partial |
| koninklijkhuis.nl | Yes | Yes (Next.js image) | Yes | Yes |
| casareal.es | No | No (fixed sizes: 636x390, 609x410, 250x226) | No | No |
| spa.gov.sa | Yes | Yes | Yes | Yes (`portalcdn.spa.gov.sa`) |

### Accessibility Features
| Site | WCAG Badge | Skip Nav | Screen Reader | Accessibility Mode | Sign Language |
|------|-----------|----------|---------------|-------------------|---------------|
| casareal.es | WAI-AA badge | Yes | ReadSpeaker TTS | Toggle mode | No |
| my.gov.sa | No | No | No | Visibility + Zoom + Sign Language | Yes |
| royal.uk | Implicit | Yes | Yes | No | No |
| orderofmalta.int | No | Yes | No | No | No |

---

## 1. SITES GOVERNAMENTAIS ANALISADOS

| Site | Stack | Destaque |
|------|-------|----------|
| **GOV.UK** | Ruby on Rails, GDS Transport font | WCAG 2.2, design system documentado |
| **Elysée.fr** | Cloudflare CDN | Presidência francesa, multilingual |
| **World Bank** | Custom CMS | Dados abertos, dashboards |
| **Orleans.fr** | TYPO3 CMS, Inter font | Portal municipal frances |
| **UK Parliament** | Custom | Formato institucional premium |
| **my.gov.sa** | IBM WebSphere Portal + DGA theme | 2000+ servicos, 320+ agencias, RTL |
| **spa.gov.sa** | Next.js | Agencia de imprensa saudita |

### GOV.UK Design System — Principios Chave
```css
:root {
  --govuk-blue: #1d70b8;
  --govuk-dark-blue: #003078;
  --govuk-light-blue: #5694ca;
  --govuk-green: #00703c;
  --govuk-red: #d4351c;
  --govuk-purple: #4c2c92;
  --govuk-black: #0b0c0c;
  --govuk-dark-grey: #505a5f;
  --govuk-mid-grey: #b1b4b6;
  --govuk-light-grey: #f3f2f1;
  --govuk-white: #ffffff;
  --govuk-yellow: #ffdd00;
  --govuk-orange: #f47738;
}
/* Font: GDS Transport (self-hosted, designed for screen legibility) */
/* WCAG 2.2 AA compliance mandatory */
/* Touch targets: minimum 44px */
```

### my.gov.sa (Saudi National Portal) — Arquitectura
- **CMS**: IBM WebSphere Portal (`wps/portal/` URL pattern, Dojo toolkit)
- **Theme**: DGA (Digital Government Authority) custom theme
- **Layout**: Arabic RTL primary with English toggle
- **Services**: 2000+ government services, 320+ agencies
- **SVG assets**: `ds-nd-logo-ar.svg`, `vision-2030-green.svg`, 13 category icons
- **Accessibility**: Visibility toggle, zoom controls, sign language support
- **Digital Identity**: `raqami.dga.gov.sa`
- **Contact**: 199099

---

## 2. SITES DINASTICOS & ORDENS ANALISADOS — COMPLETO

| Site | Stack | Destaque |
|------|-------|----------|
| **royal.uk** | Drupal 10, Raleway font, SVG crest | Familia Real Britanica |
| **orderofmalta.int** | WordPress, Asap font, 5 linguas | Ordem de Malta |
| **legiondhonneur.fr** | EB Garamond + Montserrat, gclh theme | Legiao de Honra (FR) |
| **kongehuset.dk** | Lora + Poppins, SVG coat of arms | Casa Real Dinamarquesa |
| **koninklijkhuis.nl** | Next.js, Orange theme, DCTERMS metadata | Casa Real Neerlandesa |
| **quirinale.it/onorificenze** | Custom, 1.5M+ database | Ordens da Republica Italiana |
| **kungahuset.se** | SiteVision CMS, 20+ modular CSS | Casa Real Sueca |
| **rhc.jo** (Jordania) | Bootstrap + Owl Carousel + Plyr, RTL | Corte Hashemita Jordaniana |
| **presidentti.fi** | WordPress (presidentti-stubb theme) | Presidencia Finlandesa |
| **casareal.es** | Microsoft SharePoint, ReadSpeaker TTS | Casa Real Espanhola |
| **vatican.va** | Adobe AEM | Santa Se |
| **kunaicho.go.jp** | Custom CSS, Japanese-only | Agencia da Casa Imperial do Japao |
| **imperialhouse.ru** | Traditional HTML, GIF navigation | Casa Romanov |

### Licoes de royal.uk
- SVG crest em monocromatico (`crest-blue.svg`) — nao raster
- Raleway (sans-serif geometrico) como font principal
- Cards de conteudo com crops 460x460px
- **Ouro minimo** — restricao e a marca da verdadeira prestige
- `letter-spacing: 0.25em` em labels de categoria
- Drupal 10 CMS com custom theme `kpp`
- Nenhum autoplay de media
- WebP images com Drupal image styles

### Licoes de casareal.es (Casa Real Espanhola) — NOVO
- **CMS**: Microsoft SharePoint (`GENERATOR: Microsoft SharePoint`)
- **Theme color**: `#958e6e` (muted heraldic gold/bronze)
- **CSS architecture**: Modular SharePoint (`/_layouts/15/styles/CSMR/`):
  - `fonts.css?v=202504`, `common.css`, `layout.css`, `skin.css`, `presentation.css`
  - `lightbox.css`, `highslide.css`, `slick.css`, `slick-theme.css`
  - `jquery.fancybox.css`, `jquery-ui.css`, `impresion.css` (print)
- **Gallery system**: Triple gallery JS (highslide + fancybox + slick)
- **Accessibility**: ReadSpeaker TTS (`cdn1.readspeaker.com`), skip navigation, WAI-AA badge, accessibility mode toggle
- **Languages**: 7 — Castellano, English, Catala, Euskera, Galego, Valencia
- **Coat of arms**: `logo_escudo.png` (desktop), `logo_escudo_tablet.png`, `logo_escudo_mobile.png` — NOT SVG
- **Responsive images**: Fixed sizes 636x390 (hero), 609x410 (activities), 250x226 (thumbnails)
- **Royal family**: King Felipe VI, Queen Letizia, Princess of Asturias, Infanta Sofia
- **Social**: YouTube, RSS, Twitter/X, Instagram
- **Validation badges**: WAI-AA, XHTML 1.1, CSS valid

### Licoes de kungahuset.se (Casa Real Sueca)
- **CMS**: SiteVision (Swedish enterprise CMS)
- **CSS**: 20+ separate modular files per component (kh-header.css, kh-footer.css, kh-main.css, kh-hero.css, kh-gallery.css, kh-medal-search.css)
- **Motto**: "For Sweden - With the times"
- **JS**: jQuery (preloaded), Colorbox, Justified Gallery
- **Bilingual**: SV/EN

### Licoes de rhc.jo (Jordania)
- 13 ordens reais documentadas com imagens PNG de medalhas
- Bootstrap + Owl Carousel + Slick + Animate.css + Lite YouTube + Plyr
- Design bilingue (EN/AR) com RTL (`arabic-styles.css`)
- Hierarquia clara de ordens: Al Hussein bin Ali (mais alta) → military medals
- SVG logo, quote marks, social icons
- CSRF token protection

### Licoes de koninklijkhuis.nl (Casa Real Neerlandesa)
- **Framework**: Next.js (React SSR)
- **Theme**: Orange (#f36c21 — national color)
- **SVG**: Favicon, logo, icons all SVG
- **Metadata**: DCTERMS (Dublin Core) for structured data
- **Image optimization**: Next.js built-in image optimization
- **Bilingual**: NL/EN

### Licoes de presidentti.fi (Presidencia Finlandesa)
- **CMS**: WordPress with custom `presidentti-stubb` theme
- **Build**: dist/build pipeline with content hash
- **SVG**: `logo-1.svg`
- **Languages**: 3 (FI/SV/EN)
- **Consent**: Cookiebot GDPR compliance
- **Gallery**: Valu Gallery Slider
- **Special feature**: 360-degree virtual palace tour

---

## 3. HERÁLDICA SVG — Cores de Timbre (Tinctures)

```css
:root {
  /* Metais */
  --tincture-or: #FFD700;
  --tincture-or-dark: #DAA520;
  --tincture-or-light: #FFFACD;
  --tincture-argent: #E8E8E8;

  /* Cores */
  --tincture-azure: #1a3a6c;
  --tincture-gules: #c41e3a;
  --tincture-sable: #1a1a1a;
  --tincture-vert: #1a6b3c;
  --tincture-purpure: #6b2d8b;

  /* Manchas */
  --tincture-tenne: #cd7f32;
  --tincture-sanguine: #6e1a26;
}
```

### SVG Coat of Arms Template
```svg
<svg viewBox="0 0 400 600" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="heraldic-or" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFD700"/>
      <stop offset="30%" stop-color="#FFFACD"/>
      <stop offset="60%" stop-color="#FFD700"/>
      <stop offset="100%" stop-color="#DAA520"/>
    </linearGradient>
    <filter id="coatOfArms-shadow">
      <feDropShadow dx="0" dy="4" stdDeviation="8" flood-color="rgba(0,0,0,0.3)"/>
    </filter>
    <filter id="gold-glow">
      <feGaussianBlur in="SourceGraphic" stdDeviation="3" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>

  <!-- Shield (heater shape) -->
  <path d="M200,140 L300,140 L300,320 Q300,430 200,460 Q100,430 100,320 L100,140 Z"
    fill="url(#heraldic-or)" stroke="url(#heraldic-or)" stroke-width="3"
    filter="url(#coatOfArms-shadow)"/>

  <!-- Motto scroll -->
  <g transform="translate(200,530)">
    <path d="M-120,-15 Q-100,-25 -80,-15 L80,-15 Q100,-25 120,-15
             L120,15 Q100,25 80,15 L-80,15 Q-100,25 -120,15 Z"
      fill="#2a1a00" stroke="url(#heraldic-or)" stroke-width="1.5"/>
    <text y="5" text-anchor="middle" fill="url(#heraldic-or)"
      font-family="'Playfair Display', serif" font-size="14"
      letter-spacing="3" font-variant="small-caps">TENUIT HOSTEM</text>
  </g>
</svg>
```

### SVG Maltese Cross / Order Badge
```svg
<svg viewBox="0 0 200 200" width="120" height="120">
  <defs>
    <linearGradient id="enamel-red" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#c41e3a"/><stop offset="100%" stop-color="#8b0000"/>
    </linearGradient>
    <linearGradient id="badge-gold" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#BF953F"/><stop offset="50%" stop-color="#FCF6BA"/>
      <stop offset="100%" stop-color="#AA771C"/>
    </linearGradient>
  </defs>
  <!-- 8-pointed cross -->
  <path d="M100,10 L115,55 L160,40 L145,85 L190,100
           L145,115 L160,160 L115,145 L100,190
           L85,145 L40,160 L55,115 L10,100
           L55,85 L40,40 L85,55 Z"
    fill="url(#enamel-red)" stroke="url(#badge-gold)" stroke-width="2"/>
  <!-- Center medallion -->
  <circle cx="100" cy="100" r="30" fill="url(#badge-gold)"/>
  <circle cx="100" cy="100" r="22" fill="url(#enamel-red)"/>
  <!-- Ball finials -->
  <circle cx="100" cy="15" r="5" fill="url(#badge-gold)"/>
  <circle cx="185" cy="100" r="5" fill="url(#badge-gold)"/>
  <circle cx="100" cy="185" r="5" fill="url(#badge-gold)"/>
  <circle cx="15" cy="100" r="5" fill="url(#badge-gold)"/>
</svg>
```

---

## 4. TIPOGRAFIA — Títulos Reais & Diplomáticos

```css
/* Título soberano */
.title-sovereign {
  font-family: 'Playfair Display', serif;
  font-weight: 900;
  font-size: clamp(2rem, 5vw, 4rem);
  letter-spacing: -0.02em;
  line-height: 1.1;
  text-align: center;
}

/* Honorífico (prefixo) */
.title-honorific {
  font-family: 'Inter', sans-serif;
  font-size: 0.75rem;
  font-weight: 500;
  letter-spacing: 0.35em;
  text-transform: uppercase;
  color: var(--gold);
  text-align: center;
}

/* Estilo formal completo */
.title-formal-style {
  font-family: 'Inter', sans-serif;
  font-size: 0.85rem;
  font-weight: 400;
  letter-spacing: 0.15em;
  text-transform: uppercase;
  color: #8B7E6A;
  text-align: center;
  line-height: 1.8;
}

/* Lema latino */
.motto-latin {
  font-family: 'Playfair Display', serif;
  font-style: italic;
  font-size: clamp(1.1rem, 2.5vw, 1.6rem);
  letter-spacing: 0.08em;
  text-align: center;
  color: var(--gold);
  position: relative;
  padding: 1.5rem 3rem;
}
.motto-latin::before,
.motto-latin::after {
  content: '\2726'; /* ✦ */
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
  color: var(--gold);
  opacity: 0.6;
}
.motto-latin::before { left: 0; }
.motto-latin::after { right: 0; }

/* Texto de carta/foral */
.charter-text {
  font-family: 'Cormorant Garamond', serif;
  font-size: 1.05rem;
  line-height: 2;
  color: #8B7E6A;
  text-align: justify;
  hyphens: auto;
  max-width: 680px;
}

/* Blason (descrição heráldica) */
.blazon-text {
  font-family: 'Cormorant Garamond', serif;
  font-style: italic;
  font-size: 1.05rem;
  line-height: 1.8;
  color: #8B7E6A;
  text-align: center;
  max-width: 640px;
}

/* Blackletter (cartas e decretos) */
.charter-heading {
  font-family: 'UnifrakturMaguntia', cursive;
  font-size: clamp(1.5rem, 4vw, 3rem);
  color: var(--gold);
  text-align: center;
  text-shadow: 0 2px 4px rgba(0,0,0,0.3);
}
```

---

## 5. EFEITOS METÁLICOS — Ouro Premium

```css
/* Ouro metálico premium (5 stops) */
.text-gold-metallic {
  background: linear-gradient(135deg,
    #BF953F 0%, #FCF6BA 25%, #B38728 50%, #FBF5B7 75%, #AA771C 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  filter: drop-shadow(0 2px 4px rgba(0,0,0,0.3));
}

/* Ouro shimmer animado */
.text-gold-shimmer {
  background: linear-gradient(90deg,
    #BF953F 0%, #FCF6BA 20%, #BF953F 40%, #FCF6BA 60%, #BF953F 80%, #FCF6BA 100%);
  background-size: 200% auto;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  animation: goldTextShimmer 4s linear infinite;
}
@keyframes goldTextShimmer {
  0% { background-position: 0% center; }
  100% { background-position: 200% center; }
}

/* Moldura dupla dourada */
.gold-frame-double {
  position: relative;
  padding: 1.5rem;
  border: 2px solid rgba(255,215,0,0.3);
}
.gold-frame-double::before {
  content: '';
  position: absolute;
  inset: 8px;
  border: 1px solid rgba(255,215,0,0.15);
  pointer-events: none;
}

/* Divisor triplo dourado (padrão imperial) */
.gold-divider-triple { display: flex; flex-direction: column; gap: 4px; margin: 2rem 0; }
.gold-divider-triple .line-1 { height: 1px; background: linear-gradient(90deg, transparent, rgba(255,215,0,0.15), transparent); }
.gold-divider-triple .line-2 { height: 2px; background: linear-gradient(90deg, transparent, rgba(255,215,0,0.4), transparent); }
.gold-divider-triple .line-3 { height: 1px; background: linear-gradient(90deg, transparent, rgba(255,215,0,0.15), transparent); }

/* Botão ouro premium */
.btn-gold-premium {
  background: linear-gradient(135deg, #BF953F 0%, #FCF6BA 25%, #B38728 50%, #FBF5B7 75%, #AA771C 100%);
  background-size: 200% 200%;
  color: #1a0a00;
  font-family: 'Inter', sans-serif;
  font-weight: 700;
  font-size: 0.75rem;
  letter-spacing: 0.2em;
  text-transform: uppercase;
  padding: 1rem 2.5rem;
  border: none;
  cursor: pointer;
  box-shadow: 0 2px 8px rgba(191,149,63,0.3), inset 0 1px 0 rgba(255,255,255,0.3);
  transition: all 0.4s cubic-bezier(0.25, 0.46, 0.45, 0.94);
}
.btn-gold-premium:hover {
  background-position: right center;
  box-shadow: 0 4px 20px rgba(191,149,63,0.4), 0 0 40px rgba(255,215,0,0.15);
  transform: translateY(-2px);
}

/* Selo de cera */
.wax-seal {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background: radial-gradient(circle at 35% 35%, #c41e3a, #8b0000);
  box-shadow: 0 4px 12px rgba(0,0,0,0.4), inset 0 2px 4px rgba(255,255,255,0.1);
}
```

---

## 6. TEXTURAS & PADRÕES HERÁLDICOS

```css
/* Pergaminho */
.bg-parchment {
  background:
    url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='400' height='400'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='400' height='400' filter='url(%23n)' opacity='0.04'/%3E%3C/svg%3E"),
    linear-gradient(135deg, #f5e6c8 0%, #e8d5a8 50%, #f0dbb5 100%);
}

/* Damasco (brocado) */
.bg-damask {
  background-image:
    linear-gradient(45deg, rgba(255,215,0,0.02) 25%, transparent 25%),
    linear-gradient(-45deg, rgba(255,215,0,0.02) 25%, transparent 25%),
    linear-gradient(45deg, transparent 75%, rgba(255,215,0,0.02) 75%),
    linear-gradient(-45deg, transparent 75%, rgba(255,215,0,0.02) 75%);
  background-size: 40px 40px;
  background-position: 0 0, 0 20px, 20px -20px, -20px 0;
}

/* Flor-de-lis tiling */
.bg-fleurdelis {
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='60' height='80' viewBox='0 0 60 80'%3E%3Cpath d='M30 8c-3 0-5 4-5 8 0 3 1 5 3 7-4-2-8-1-10 2-2 3-1 7 2 9 2 1 4 1 6 0l-3 6h14l-3-6c2 1 4 1 6 0 3-2 4-6 2-9-2-3-6-4-10-2 2-2 3-4 3-7 0-4-2-8-5-8z' fill='rgba(255,215,0,0.03)'/%3E%3C/svg%3E");
  background-repeat: repeat;
  background-size: 60px 80px;
}

/* Letra iluminada */
.illuminated-initial {
  float: left;
  font-family: 'Playfair Display', serif;
  font-weight: 900;
  font-size: 4rem;
  line-height: 0.8;
  padding: 0.3em 0.15em 0.1em 0;
  background: linear-gradient(135deg, #BF953F, #FCF6BA, #B38728);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}
```

---

## 7. LAYOUTS — Páginas Cerimoniais

```css
/* Página cerimonial */
.ceremonial-page {
  max-width: 960px;
  margin: 0 auto;
  padding: 4rem 2rem;
}

/* Apresentação de Armas (achievement) */
.achievement-presentation {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1.5rem;
  padding: 3rem 1rem;
}

/* Hierarquia de ordem */
.order-hierarchy {
  display: flex;
  flex-direction: column;
  max-width: 600px;
  margin: 0 auto;
}
.order-hierarchy .grade {
  display: flex;
  align-items: center;
  gap: 1.5rem;
  padding: 1.2rem 2rem;
  border-left: 2px solid rgba(255,215,0,0.15);
  transition: all 0.3s ease;
}
.order-hierarchy .grade:hover {
  border-left-color: var(--gold);
  background: rgba(255,215,0,0.02);
}

/* Galeria de retratos */
.gallery-portraits {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: 1.5rem;
  max-width: 1000px;
}
.portrait-card {
  text-align: center;
  padding: 1.5rem;
  background: rgba(255,255,255,0.02);
  border: 1px solid rgba(255,215,0,0.08);
  transition: all 0.4s ease;
}
.portrait-card:hover {
  border-color: rgba(255,215,0,0.2);
  transform: translateY(-4px);
}
.portrait-card .portrait-frame {
  width: 100px;
  height: 100px;
  border-radius: 50%;
  border: 2px solid rgba(255,215,0,0.2);
  margin: 0 auto 1rem;
  overflow: hidden;
}

/* Tabela de precedência */
.precedence-table th {
  font-family: 'Inter', sans-serif;
  font-size: 0.65rem;
  font-weight: 700;
  letter-spacing: 0.3em;
  text-transform: uppercase;
  color: var(--gold);
  padding: 1rem 1.5rem;
  border-bottom: 1px solid rgba(255,215,0,0.2);
}
```

---

## 8. COMPONENTE REACT — Achievement of Arms

```tsx
import { motion } from 'framer-motion';

interface AchievementProps {
  motto: string;
  blazon: string;
  honorific: string;
  title: string;
  formalStyle: string;
  crestSvg?: React.ReactNode;
}

export function AchievementOfArms({ motto, blazon, honorific, title, formalStyle, crestSvg }: AchievementProps) {
  return (
    <section className="relative py-20 overflow-hidden">
      <div className="absolute inset-0 bg-damask opacity-50" />
      <div className="relative z-10 max-w-4xl mx-auto px-4">
        <motion.p className="title-honorific mb-4"
          initial={{ opacity: 0, y: -20 }} whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}>{honorific}</motion.p>
        <motion.h2 className="title-sovereign text-gold-metallic mb-6"
          initial={{ opacity: 0, y: 30 }} whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }} transition={{ delay: 0.2 }}>{title}</motion.h2>
        <div className="gold-divider-triple max-w-xs mx-auto mb-8">
          <div className="line-1" /><div className="line-2" /><div className="line-3" />
        </div>
        <div className="achievement-presentation">
          <motion.div initial={{ opacity: 0, scale: 0.9 }}
            whileInView={{ opacity: 1, scale: 1 }} viewport={{ once: true }}
            transition={{ delay: 0.3 }}>{crestSvg}</motion.div>
          <motion.p className="motto-latin"
            initial={{ opacity: 0 }} whileInView={{ opacity: 1 }}
            viewport={{ once: true }} transition={{ delay: 0.5 }}>{motto}</motion.p>
          <motion.p className="blazon-text"
            initial={{ opacity: 0, y: 20 }} whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }} transition={{ delay: 0.6 }}>{blazon}</motion.p>
          <motion.p className="title-formal-style mt-6"
            initial={{ opacity: 0 }} whileInView={{ opacity: 1 }}
            viewport={{ once: true }} transition={{ delay: 0.7 }}>{formalStyle}</motion.p>
        </div>
      </div>
    </section>
  );
}
```

---

## 9. PRINCÍPIOS UNIVERSAIS — SITES INSTITUCIONAIS

### Padrões Comuns (GOV.UK, royal.uk, orderofmalta.int, Elysée)
1. **Whitespace generoso** — 2-4rem entre secções
2. **Tipografia hierárquica** — small-caps para categorias, serif para nomes
3. **SVG para brasões** — infinitamente escalável, estilizável via CSS
4. **Monocromático para crests** — azul ou branco, raramente a cores
5. **Nenhum autoplay** — media reproduz apenas por acção do utilizador
6. **Alto contraste** — WCAG 2.2 AA obrigatório
7. **Conteúdo primeiro** — decoração contida, nunca excessiva
8. **Mobile-first** — responsivo obrigatório
9. **Multilingual** — mínimo 2 línguas (EN + nativa)
10. **Acessibilidade** — touch targets ≥44px, keyboard navigation

### Restrições de Ouro
- **royal.uk**: Ouro quase ausente. Azul e branco dominam.
- **orderofmalta.int**: Ouro apenas no shield heráldico e bordas subtis.
- **GOV.UK**: Zero ouro. Azul institucional.
- **Regra**: Máximo 2 elementos dourados visíveis em simultâneo no viewport.

---

## 10. ORDENS DINÁSTICAS — Referência de Estrutura

### Modelo de Dados (baseado em rhc.jo)
```tsx
interface DynasticOrder {
  id: string;
  name: string;           // "Order of Al Hussein bin Ali"
  nameNative?: string;    // "وسام الحسين بن علي"
  rank: number;           // 1 = highest
  type: 'civil' | 'military' | 'both';
  degrees: number;        // 5 = Grand Cordon, Commander, Officer, Member, etc.
    description: string;
  insigniaSvg?: string;
  ribbonColors: string[]; // CSS gradient stops
  eligibility: string;
  image?: string;
}

// Exemplo: 13 ordens da Jordânia
const jordanianOrders: DynasticOrder[] = [
  {
    id: 'al-hussein-bin-ali',
    name: 'Order of Al Hussein bin Ali',
    rank: 1,
    type: 'civil',
    degrees: 1,
    description: 'Highest civilian honour. Awarded to kings, princes and heads of states.',
    ribbonColors: ['#c41e3a', '#8b0000'],
    eligibility: 'Kings, princes, heads of state',
  },
  // ...
];
```

### Display de Ordens — Card Pattern
```tsx
function OrderCard({ order }: { order: DynasticOrder }) {
  return (
    <motion.div
      className="insignia-card"
      whileHover={{ borderColor: 'rgba(255,215,0,0.25)', y: -2 }}
    >
      {/* SVG insignia */}
      <div className="w-24 h-24 mx-auto">
        <img src={order.insigniaSvg} alt={order.name} className="w-full h-full object-contain" />
      </div>
      <h3 className="insignia-name">{order.name}</h3>
      <p className="insignia-class">{order.degrees} degree{order.degrees > 1 ? 's' : ''}</p>
      <p className="text-xs text-[#6b7280] mt-2">{order.description}</p>
      {/* Ribbon bar */}
      <div className="ribbon-bar mt-3 justify-center">
        <div className="ribbon" style={{
          background: `linear-gradient(180deg, ${order.ribbonColors.join(', ')})`
        }} />
      </div>
    </motion.div>
  );
}
```

---

## 11. DOS & DON'TS — Design Heráldico/Dinástico

### DO
1. SVG exclusivo para artwork heráldico
2. Variantes monocromáticas do crest (dark/light backgrounds)
3. Gradiente metálico 5-stop (#BF953F / #FCF6BA / #B38728 / #FBF5B7 / #AA771C)
4. Whitespace generoso (2-4rem) à volta de elementos heráldicos
5. Lemas latinos em italic serif com ornamentos flanqueadores
6. `background-clip: text` para texto dourado (nunca `text-shadow`)
7. Dupla moldura (exterior + interior) para documentos formais
8. Animações subtis (4s+, opacidade baixa)
9. Sistema de timbres como fundação da paleta
10. Layout achievement tradicional (crest acima, shield centro, motto abaixo)

### DO NOT
1. Nunca raster para brasões (blur em retina)
2. Nunca animar o brasão em si (símbolo solene, fixo)
3. Nunca mais de 3 font families por página
4. Nunca ouro brilhante em fundo claro (usar burnished/dark gold)
5. Nunca agrupar decorações sem espaçamento e labels claros
6. Nunca abreviar honoríficos em contextos cerimoniais
7. Nunca `text-shadow` para efeitos dourados (usar background-clip gradient)
8. Nunca mais de 2 elementos dourados visíveis em simultâneo
9. Nunca blackletter para body text (apenas para charter/decrees)
10. Nunca autoplay de media institucional

---

---

## 12. SITES CONFIRMED UNREACHABLE / NONEXISTENT

The following sites were attempted across 3 research sessions but could not be analyzed:
- **hermandadtoisondoro.com** (Spanish Golden Fleece) — rate limited / network error
- **ordenvellocino.com** (Golden Fleece alternate) — network error
- **toisonline.be** (Belgian Golden Fleece) — rate limited
- **royalthaigov.or.th** (Thai Royal) — network error
- **fondation-orleans.org** (French Royal House) — network error
- **imperialhouseofhabsburg.org** — 500 error across multiple sessions
- **imperialhouseofethiopia.org** — 500 error
- **brasilimperial.org** — 500 error
- **casasavoya.it** — 500 error
- **ordenaisoro.fi** — 500 error
- **alliance-royale.com** — domain parking page (phpnet.org), not a real website
- **habsburg.net** — empty response, no content
- **orleans.fr** — resolves to city of Orleans municipal site, not royal house
- **casarealportuguesa.com** — only accessible via Internet Archive
- **casa-real.pt** — resolves to a bed & breakfast, not Portuguese royal house
- **royalpalace.se** — domain parking
- **kaiserquelle.eu** — network error
- **otanesen.org** — network error
- **saudiembassy.net** — network error

---

## 13. RECOMMENDED STACK — Dynastic Order Website

Based on analysis of 19 successfully analyzed sites:

### Core Framework
- **Next.js 14+** (used by koninklijkhuis.nl, spa.gov.sa) — SSR, image optimization, i18n routing
- **React 19** + **TypeScript** — type safety, component architecture
- **Tailwind CSS 4** — utility-first, design tokens via CSS variables

### Typography (based on most successful patterns)
- **Titles/Honorifics**: Playfair Display 900 (serif, formal) — as used in project
- **Body/Formal**: Inter 400-600 (sans-serif, readable) — as used in project
- **Latin mottos**: Cormorant Garamond italic (elegant serif) — as used in project
- **Charter/Decrees**: UnifrakturMaguntia (blackletter, ceremonial only)

### Heraldry Implementation
- **SVG exclusively** for all coats of arms (follows royal.uk, kongehuset.dk patterns)
- **Monochrome variants** for dark/light contexts (royal.uk pattern)
- **Full-color shield** with proper tincture gradients (Order of Malta pattern)
- **Responsive crest** via SVG (avoids casareal.es's 3-PNG approach)

### Multilingual Strategy
- **Minimum 3 languages** (EN + FR + native) — most sites support 2-7
- **WPML-style language switcher** in header (Order of Malta pattern)
- **RTL support** with separate stylesheet (Jordan `arabic-styles.css` pattern)
- **Language-aware routing** via Next.js i18n

### Accessibility (based on casareal.es best practices)
- WAI-AA compliance badge
- Skip navigation links
- ReadSpeaker or similar TTS integration
- Accessibility mode toggle
- Touch targets minimum 44px (GOV.UK standard)

### Image Strategy
- WebP format with fallbacks (follows royal.uk, kongehuset.dk)
- Next.js `<Image>` component for automatic optimization
- CDN for static assets (follows spa.gov.sa `portalcdn` pattern)
- Responsive srcset (avoids casareal.es's fixed-size approach)

### Gallery System
- Single modern solution (NOT casareal.es's triple-library approach)
- Lightbox with keyboard navigation
- Justified/masonry layout option (follows kungahuset.se)
- Video embedding (follows rhc.jo's Lite YouTube + Plyr)

---

*Fontes: 19 sites analisados com sucesso de um total de 38 tentativas — royal.uk, orderofmalta.int, legiondhonneur.fr, monarchy.be, kongehuset.dk, koninklijkhuis.nl, quirinale.it, kungahuset.se, rhc.jo, presidentti.fi, casareal.es, my.gov.sa, spa.gov.sa, vatican.va, kunaicho.go.jp, imperialhouse.ru, almanachdegotha.org, holysepulchre.net, GOV.UK Design System — Pesquisa Maio 2026 (3 sessoes)*

---
name: AILEX Framework — Cowork & Collaboration Systems
description: Design patterns de coworking, dashboards, collaboration tools, e system UI — permanente
type: reference
originSessionId: f65b6ee6-7187-4c49-af68-c56676c11013
---
# AILEX FRAMEWORK — COWORK & COLLABORATION SYSTEMS v1.0

Pesquisa: Maio 2026 | Permanente

---

## 1. COWORKING SHOWCASE — Sites Analisados

| Site | Stack | Filosofia | Destaque |
|------|-------|-----------|----------|
| **WeWork** | Custom, imgix CDN, Apercu Pro | Volume/Corporate | Fortune 100 trust wall |
| **Second Home** | WordPress by Project Simply | Creative/Boutique | Video hero + location tabs |
| **Soho House** | Nuxt.js, Vimeo CDN, HKGrotesk + Cardo | Luxury/Exclusive | "Apply for membership" |
| **Fora** | Next.js + Sanity.io CMS | Premium/Modern | 5 Activity Modes |
| **The Office Group** | Next.js + Sanity.io | Corporate parent | Self-hosted fonts + preloading |
| **NeueHouse** | Webflow | Exclusive/Mysterious | "Inquire if you are curious" |

---

## 2. FÓRMULA IDEAL — COWORKING WEBSITE

### Path Premium/Boutique (recomendado para marcas imperiais)

| Elemento | Fonte | Prioridade |
|----------|-------|------------|
| Video hero com location tabs | Second Home | Must-have |
| Fotografia editorial premium | Soho House | Must-have |
| Activity Modes (5 modos) | Fora | Must-have |
| Trust logo wall | WeWork | Must-have |
| "Apply for membership" flow | Soho House | Recomendado |
| Preços transparentes | Second Home | Recomendado |
| Cultural Programme | Second Home | Recomendado |
| Location image grid | Soho House | Must-have |

### Hero Pattern — Video Background
```tsx
function CoworkHero() {
  return (
    <section className="relative h-screen overflow-hidden">
      {/* Video */}
      <video autoPlay muted loop playsInline
        className="absolute inset-0 w-full h-full object-cover">
        <source src="/hero-video.mp4" type="video/mp4" />
      </video>
      {/* Dark overlay */}
      <div className="absolute inset-0 bg-black/40" />
      {/* Content */}
      <div className="relative z-10 flex flex-col items-center justify-center h-full text-center px-4">
        <motion.h1
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
          className="text-5xl md:text-7xl font-display text-white mb-6"
        >
          Workspace as Creative as You
        </motion.h1>
        {/* Location tabs */}
        <div className="flex gap-4">
          {locations.map(loc => (
            <button key={loc.id} className="px-6 py-2 border border-white/20 text-white text-sm
              hover:bg-white/10 transition-all backdrop-blur-sm">
              {loc.name}
            </button>
          ))}
        </div>
      </div>
    </section>
  )
}
```

### Activity Modes Section (Fora Pattern)
```tsx
const activityModes = [
  { icon: Users, label: 'Collaborate', desc: 'Open spaces for teamwork' },
  { icon: Brain, label: 'Focus', desc: 'Quiet zones for deep work' },
  { icon: Battery, label: 'Recharge', desc: 'Wellness & relaxation' },
  { icon: MessageCircle, label: 'Socialise', desc: 'Lounge & café areas' },
  { icon: BookOpen, label: 'Learn', desc: 'Events & workshops' },
]

function ActivityModes() {
  return (
    <section className="py-24 px-4">
      <div className="max-w-6xl mx-auto">
        <div className="grid grid-cols-2 md:grid-cols-5 gap-6">
          {activityModes.map((mode, i) => (
            <motion.div
              key={mode.label}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.1 }}
              className="flex flex-col items-center text-center p-6
                bg-white/3 border border-white/6 rounded-xl
                hover:border-white/12 hover:bg-white/5 transition-all"
            >
              <mode.icon className="w-8 h-8 text-[#FFD700] mb-3" />
              <h3 className="text-sm font-medium text-white mb-1">{mode.label}</h3>
              <p className="text-xs text-[#6b7280]">{mode.desc}</p>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  )
}
```

---

## 3. DASHBOARD & ADMIN PANEL — Design System

### 3.1 Layout Grid
```css
.dashboard-layout {
  display: grid;
  grid-template-columns: 240px 1fr;
  grid-template-rows: 48px 1fr;
  height: 100vh;
  overflow: hidden;
}
.dashboard-sidebar {
  width: 240px;
  border-right: 1px solid rgba(255,255,255,0.06);
  transition: width 200ms cubic-bezier(0.25, 0.46, 0.45, 0.94);
}
.dashboard-sidebar.collapsed { width: 56px; }
.dashboard-header { height: 48px; }
.dashboard-content { overflow-y: auto; padding: 24px; }
```

### 3.2 Bento Grid Widgets
```css
.bento-dashboard {
  display: grid;
  grid-template-columns: repeat(12, 1fr);
  gap: 16px;
}
.widget-sm   { grid-column: span 3; }
.widget-md   { grid-column: span 4; }
.widget-lg   { grid-column: span 6; }
.widget-xl   { grid-column: span 8; }
.widget-full { grid-column: span 12; }
.widget-tall { grid-row: span 2; }

@media (max-width: 1023px) {
  .widget-sm, .widget-md, .widget-lg, .widget-xl { grid-column: span 6; }
}
@media (max-width: 639px) {
  .widget-sm, .widget-md, .widget-lg, .widget-xl, .widget-full { grid-column: span 12; }
}
```

### 3.3 Stat Cards
```tsx
function StatCard({ label, value, trend, trendValue }) {
  return (
    <motion.div
      className="bg-white/3 border border-white/6 rounded-xl p-5 relative overflow-hidden"
      whileHover={{ borderColor: 'rgba(255,255,255,0.12)', y: -2 }}
    >
      <span className="text-sm text-[#8899aa]">{label}</span>
      <div className="text-2xl font-bold text-white mt-1 font-mono tabular-nums">
        {value.toLocaleString()}
      </div>
      <div className={`flex items-center gap-1 mt-2 text-sm
        ${trend === 'up' ? 'text-[#22c55e]' : 'text-[#ef4444]'}`}>
        <TrendIcon direction={trend} />
        <span>{trendValue}%</span>
        <span className="text-[#6b7280] text-xs ml-1">vs last period</span>
      </div>
    </motion.div>
  )
}
```

### 3.4 Data Table (Stripe-style)
```css
.data-table { width: 100%; border-collapse: separate; border-spacing: 0; font-size: 14px; }
.data-table thead th {
  padding: 12px 16px; text-align: left; font-weight: 500; font-size: 12px;
  text-transform: uppercase; letter-spacing: 0.05em; color: #6b7280;
  border-bottom: 1px solid rgba(255,255,255,0.06);
  background: rgba(255,255,255,0.02); position: sticky; top: 0; z-index: 1;
}
.data-table tbody tr { transition: background 120ms; }
.data-table tbody tr:hover { background: rgba(255,255,255,0.03); }
.data-table tbody td {
  padding: 14px 16px; border-bottom: 1px solid rgba(255,255,255,0.04);
}
```

### 3.5 List View (Linear-style)
```css
.issue-row {
  display: flex; align-items: center; gap: 8px;
  padding: 6px 16px; border-bottom: 1px solid rgba(255,255,255,0.04);
  cursor: pointer; transition: background 120ms;
}
.issue-row:hover { background: rgba(255,255,255,0.04); }
.status-dot { width: 16px; height: 16px; border-radius: 50%; border: 1.5px solid currentColor; }
.status-done { background: currentColor; color: #22c55e; }
.status-in-progress { border-color: #f59e0b; border-style: dashed; }
.status-todo { border-color: #6b7280; }
```

---

## 4. COMMAND PALETTE (Raycast/Linear Pattern)

```tsx
function CommandPalette({ isOpen, onClose }) {
  return (
    <AnimatePresence>
      {isOpen && (
        <>
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}
            exit={{ opacity: 0 }} onClick={onClose}
            className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50" />
          <motion.div
            initial={{ opacity: 0, scale: 0.96, y: -10 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.96, y: -10 }}
            transition={{ duration: 0.15 }}
            className="fixed top-[20%] left-1/2 -translate-x-1/2 w-[640px] max-h-[420px]
              bg-[#0f1015]/95 backdrop-blur-xl border border-white/10 rounded-xl shadow-2xl z-50"
          >
            <div className="flex items-center gap-3 px-4 h-12 border-b border-white/6">
              <SearchIcon className="text-[#6b7280]" size={16} />
              <input className="flex-1 bg-transparent text-sm outline-none placeholder-[#6b7280]"
                placeholder="Type a command..." autoFocus />
              <kbd className="text-[10px] text-[#6b7280] bg-white/5 px-1.5 py-0.5 rounded
                border border-white/10">ESC</kbd>
            </div>
            <div className="p-2 max-h-[340px] overflow-y-auto">
              {/* Results */}
            </div>
          </motion.div>
        </>
      )}
    </AnimatePresence>
  )
}
```

---

## 5. NOTIFICATION & TOAST SYSTEM

```tsx
const toastColors = {
  success: { bg: 'rgba(34,197,94,0.1)', border: 'rgba(34,197,94,0.2)', icon: '#22c55e' },
  error:   { bg: 'rgba(239,68,68,0.1)', border: 'rgba(239,68,68,0.2)', icon: '#ef4444' },
  warning: { bg: 'rgba(245,158,11,0.1)', border: 'rgba(245,158,11,0.2)', icon: '#f59e0b' },
  info:    { bg: 'rgba(99,91,255,0.1)', border: 'rgba(99,91,255,0.2)', icon: '#635BFF' },
}

function Toast({ type, title, message }) {
  const c = toastColors[type]
  return (
    <motion.div
      initial={{ opacity: 0, y: 50, scale: 0.95 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      exit={{ opacity: 0, x: 200, scale: 0.95 }}
      transition={{ type: 'spring', stiffness: 300, damping: 25 }}
      style={{ background: c.bg, backdropFilter: 'blur(20px)',
        border: `1px solid ${c.border}`, borderRadius: 12, padding: '12px 16px' }}
    >
      <p className="font-medium text-sm">{title}</p>
      {message && <p className="text-xs text-[#8899aa] mt-1">{message}</p>}
    </motion.div>
  )
}
```

---

## 6. REAL-TIME COLLABORATION UI

### 6.1 Avatar Stack
```tsx
function AvatarStack({ users, max = 4 }) {
  return (
    <div className="flex items-center -space-x-2">
      {users.slice(0, max).map((user, i) => (
        <motion.div key={user.id} initial={{ opacity: 0, x: -10 }}
          animate={{ opacity: 1, x: 0 }} transition={{ delay: i * 0.05 }}>
          <div className="w-7 h-7 rounded-full border-2 border-[#0a1628] overflow-hidden">
            <img src={user.avatar} className="w-full h-full object-cover" />
          </div>
          {user.isOnline && (
            <div className="absolute -bottom-0.5 -right-0.5 w-2.5 h-2.5 rounded-full
              bg-[#22c55e] border-2 border-[#0a1628]" />
          )}
        </motion.div>
      ))}
      {users.length > max && (
        <div className="w-7 h-7 rounded-full border-2 border-[#0a1628] bg-white/10
          flex items-center justify-center text-[10px] text-[#8899aa]">+{users.length - max}</div>
      )}
    </div>
  )
}
```

### 6.2 Real-Time Cursor (Figma-style)
```tsx
function RemoteCursor({ user, position }) {
  return (
    <motion.div animate={{ x: position.x, y: position.y }}
      transition={{ type: 'spring', stiffness: 500, damping: 40, mass: 0.5 }}
      className="fixed pointer-events-none z-[100]">
      <svg width="16" height="20"><path d="M0 0L16 12L8 12L4 20L0 0Z" fill={user.color} /></svg>
      <div className="mt-1 px-2 py-0.5 rounded text-[10px] font-medium text-white"
        style={{ background: user.color }}>{user.name}</div>
    </motion.div>
  )
}
```

---

## 7. KANBAN BOARD (Trello/Linear)

```tsx
import { Reorder } from 'framer-motion'

function KanbanColumn({ column }) {
  return (
    <div className="flex-shrink-0 w-[280px] flex flex-col">
      <div className="flex items-center gap-2 px-2 py-3">
        <column.icon size={14} style={{ color: column.color }} />
        <span className="text-sm font-medium">{column.title}</span>
        <span className="text-xs text-[#6b7280]">{column.items.length}</span>
      </div>
      <Reorder.Group axis="y" values={column.items}
        onReorder={(items) => handleReorder(column.id, items)}
        className="flex flex-col gap-2 flex-1 p-1">
        {column.items.map(item => (
          <Reorder.Item key={item.id} value={item}
            className="bg-white/3 border border-white/6 rounded-lg p-3 cursor-grab"
            whileDrag={{ scale: 1.03, boxShadow: '0 8px 30px rgba(0,0,0,0.3)' }}>
            <p className="text-sm">{item.title}</p>
          </Reorder.Item>
        ))}
      </Reorder.Group>
    </div>
  )
}
```

---

## 8. MODAL & OVERLAY

```tsx
function Modal({ isOpen, onClose, title, children }) {
  return (
    <AnimatePresence>
      {isOpen && (
        <>
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
            onClick={onClose} className="fixed inset-0 bg-black/60 backdrop-blur-sm z-40" />
          <div className="fixed inset-0 flex items-center justify-center z-50 pointer-events-none">
            <motion.div
              initial={{ opacity: 0, scale: 0.95, y: 10 }}
              animate={{ opacity: 1, scale: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.95, y: 10 }}
              className="bg-[#0f1015] border border-white/10 rounded-xl w-full max-w-[520px]
                max-h-[85vh] overflow-hidden shadow-2xl pointer-events-auto">
              <div className="flex items-center justify-between px-6 py-4 border-b border-white/6">
                <h2 className="text-base font-semibold">{title}</h2>
                <button onClick={onClose} className="text-[#6b7280] hover:text-white"><XIcon /></button>
              </div>
              <div className="px-6 py-4 overflow-y-auto max-h-[60vh]">{children}</div>
            </motion.div>
          </div>
        </>
      )}
    </AnimatePresence>
  )
}
```

---

## 9. SKELETON & LOADING

```tsx
function Skeleton({ className, variant = 'rect' }) {
  const v = { rect: 'rounded-lg', circle: 'rounded-full', text: 'rounded h-4' }
  return <div className={`bg-white/5 animate-pulse ${v[variant]} ${className}`} />
}

function DashboardSkeleton() {
  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <Skeleton variant="text" className="w-48 h-6" />
        <Skeleton variant="rect" className="w-32 h-9" />
      </div>
      <div className="grid grid-cols-4 gap-4">
        {[...Array(4)].map((_, i) => (
          <div key={i} className="bg-white/3 rounded-xl p-5 space-y-3">
            <Skeleton variant="text" className="w-24 h-3" />
            <Skeleton variant="text" className="w-32 h-8" />
          </div>
        ))}
      </div>
    </div>
  )
}
```

---

## 10. DESIGN TOKENS — Dashboard

```css
:root {
  --sidebar-width: 240px;
  --sidebar-collapsed: 56px;
  --header-height: 48px;
  --content-max-width: 1400px;

  --surface-0: #08090a;
  --surface-1: #0f1015;
  --surface-2: #161820;
  --surface-3: #1e2028;

  --text-primary: #FFFFFF;
  --text-secondary: #c0ccdd;
  --text-tertiary: #8899aa;
  --text-quaternary: #6b7280;

  --border-subtle: rgba(255,255,255,0.04);
  --border-default: rgba(255,255,255,0.06);
  --border-strong: rgba(255,255,255,0.12);

  --color-success: #22c55e;
  --color-warning: #f59e0b;
  --color-error: #ef4444;
  --color-info: #635BFF;

  --duration-fast: 120ms;
  --duration-normal: 200ms;
  --duration-slow: 300ms;
  --ease-default: cubic-bezier(0.25, 0.46, 0.45, 0.94);

  --font-sans: 'InterVariable', 'Inter', sans-serif;
  --font-mono: 'Geist Mono', monospace;

  --z-sidebar: 30;
  --z-header: 40;
  --z-modal: 80;
  --z-toast: 90;
  --z-tooltip: 100;
}
```

---

## 11. TYPOGRAPHY — Cowork/Dashboard

| Uso | Fonte | Peso |
|-----|-------|------|
| Headings dashboard | Inter Variable / Geist | 600-700 |
| Body dashboard | Inter Variable | 400-500 |
| Mono (código, IDs) | Geist Mono / JetBrains Mono | 400 |
| Display (hero) | Playfair Display | 700 |
| Serif accent | Cormorant Garamond | 500 |

---

## 12. ANIMATION PATTERNS — Dashboard

### Animated Counter
```tsx
function AnimatedCounter({ value, duration = 1 }) {
  const ref = useRef(null)
  const inView = useInView(ref, { once: true })
  useEffect(() => {
    if (!inView || !ref.current) return
    gsap.from(ref.current, {
      textContent: 0, duration, ease: 'power2.out',
      snap: { textContent: 1 },
      onUpdate() { ref.current.textContent = Math.round(parseFloat(ref.current.textContent)).toLocaleString() }
    })
  }, [inView, value])
  return <span ref={ref}>{value.toLocaleString()}</span>
}
```

### Dashboard Page Transitions
```tsx
function DashboardTransition({ children, pathname }) {
  return (
    <AnimatePresence mode="wait">
      <motion.div key={pathname}
        initial={{ opacity: 0, x: 12 }} animate={{ opacity: 1, x: 0 }}
        exit={{ opacity: 0, x: -12 }}
        transition={{ duration: 0.2, ease: [0.25, 0.46, 0.45, 0.94] }}>
        {children}
      </motion.div>
    </AnimatePresence>
  )
}
```

---

## 13. TOP DESIGN INFLUENCES (Ranked)

1. **Linear** — Sidebar, list view, keyboard shortcuts, dark theme
2. **Vercel Dashboard** — Clean deployment UI, real-time logs
3. **Stripe Dashboard** — Data visualization, glassmorphism panels
4. **Raycast** — Command palette paradigm
5. **Notion** — Collaborative editing, block-based content
6. **Soho House** — Lifestyle branding, editorial photography
7. **Fora** — Activity modes, modern stack (Next.js + Sanity)
8. **Second Home** — Video hero, cultural programme

---

## 14. TECHNICAL RECOMMENDATIONS

- **Framework**: Next.js + Sanity.io (proven by Fora + The Office Group)
- **Typography**: Geometric sans-serif (HKGrotesk / Apercu Pro) + elegant serif (Cardo)
- **Colors**: Dark/moody heroes, warm accents, avoid generic blue/white
- **Image CDN**: imgix or Sanity CDN for dynamic optimization
- **Video CDN**: Vimeo (proven by Soho House)
- **Performance**: Self-hosted fonts with preloading
- **Mobile**: Card-based layouts, responsive at 375px
- **Keyboard**: Cmd+K command palette, arrow navigation, tab support

---

*Fontes: WeWork, Second Home, Soho House, Fora, The Office Group, NeueHouse, Linear, Vercel, Stripe, Raycast, Notion, Figma, Awwwards, Dribbble, Behance — Pesquisa Maio 2026*

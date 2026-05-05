---
name: AILEX Framework — Icons & Complete Libraries
description: Bibliotecas de ícones (15+ libraries), SVG workflows, animated icons, e ecossistema completo de 20 categorias de libraries React/web — permanente
type: reference
originSessionId: f65b6ee6-7187-4c49-af68-c56676c11013
---
# AILEX FRAMEWORK — ICONS & COMPLETE LIBRARIES v1.0

Pesquisa: Maio 2026 | Permanente

---

# PARTE I — ICON LIBRARIES

---

## 1. LUCIDE REACT — RECOMENDADO PRINCIPAL

| | |
|---|---|
| **Site** | lucide.dev |
| **Install** | `npm install lucide-react` |
| **Icons** | ~1,800+ |
| **Estilo** | Outline (24x24 grid, stroke-based) |
| **Licença** | MIT |
| **Porquê melhor** | Tree-shakable, TypeScript nativo, ISR/SSR ready, tamanho minúsculo por ícone (~200-500 bytes) |

```tsx
import { Camera, Home, Search, Settings, Crown, Swords, Globe, Shield, Star } from 'lucide-react'

// Uso básico
<Camera color="red" size={48} strokeWidth={1.5} />

// Com Tailwind
<Home className="w-6 h-6 text-[#C9A84C]" />

// Props disponíveis
<Search
  size={24}              // default: 24
  color="#C9A84C"        // default: "currentColor"
  strokeWidth={1.5}      // default: 2
  absoluteStrokeWidth    // mantém stroke width ao escalar
/>

// Ícone animado (rotate)
<motion.div animate={{ rotate: 360 }} transition={{ duration: 2, repeat: Infinity }}>
  <Settings className="w-5 h-5" />
</motion.div>

// Ícone condicional
{isActive ? <CheckCircle className="text-green-500" /> : <Circle className="text-gray-500" />}
```

### Lucide — Categorias Principais
| Categoria | Exemplos |
|-----------|----------|
| Arrows | ArrowUp, ArrowDown, ArrowLeft, ArrowRight, ChevronDown, ChevronUp, MoveRight |
| Communication | MessageCircle, Mail, Phone, Bell, Send, Hash |
| Media | Camera, Image, Video, Music, Mic, Volume2, Play, Pause |
| Navigation | Home, Menu, X, Search, Settings, User, LogOut |
| Objects | Crown, Shield, Sword, Star, Award, Trophy, Medal |
| Design | Palette, Brush, PenTool, Layers, Grid, Layout |
| Map | MapPin, Globe, Compass, Navigation |
| Finance | DollarSign, CreditCard, Wallet, TrendingUp, TrendingDown |
| Weather | Sun, Moon, Cloud, CloudRain, Snowflake, Thermometer |
| File | File, FileText, FilePlus, Download, Upload, FolderOpen |
| Status | Check, CheckCircle, X, XCircle, AlertTriangle, Info, Loader2 |

---

## 2. HEROICONS — By Tailwind Labs

| | |
|---|---|
| **Site** | heroicons.com |
| **Install** | `npm install @heroicons/react` |
| **Icons** | ~300 |
| **Estilos** | outline/24, solid/24, mini/20, micro/16 |
| **Licença** | MIT |

```tsx
import { BeakerIcon, GlobeAltIcon } from '@heroicons/react/24/solid'
import { Bars3Icon } from '@heroicons/react/24/outline'
import { MagnifyingGlassIcon } from '@heroicons/react/20/solid'

<BeakerIcon className="h-6 w-6 text-blue-500" />
<GlobeAltIcon className="h-8 w-8 text-[#C9A84C]" />
```

---

## 3. PHOSPHOR ICONS — 6 Weight Variants

| | |
|---|---|
| **Site** | phosphoricons.com |
| **Install** | `npm install @phosphor-icons/react` |
| **Icons** | ~7,000+ |
| **Estilos** | thin, light, regular, bold, fill, duotone |
| **Licença** | MIT |

```tsx
import { Horse, Crown, Shield, Sword } from '@phosphor-icons/react'

<Horse size={32} />
<Crown size={48} weight="fill" color="#C9A84C" />
<Shield size={24} weight="duotone" />
// weights: 'thin' | 'light' | 'regular' | 'bold' | 'fill' | 'duotone'
```

---

## 4. TABLER ICONS — Maior Conjunto Free

| | |
|---|---|
| **Site** | tabler.io/icons |
| **Install** | `npm install @tabler/icons-react` |
| **Icons** | 6,092+ |
| **Estilo** | Outline (24x24, 2px stroke) |
| **Licença** | MIT (free) |

```tsx
import { IconCrown, IconSword, IconGlobe } from '@tabler/icons-react'

<IconCrown size={24} stroke={1.5} color="#C9A84C" />
<IconGlobe size={32} className="text-white" />
```

---

## 5. ICONOIR — Consistente e Minimal

| | |
|---|---|
| **Site** | iconoir.com |
| **Install** | `npm install iconoir-react` |
| **Icons** | 1,671+ |
| **Estilo** | Outline (24x24, 1.5px stroke) |
| **Licença** | MIT |

```tsx
import { Crown, Sword, Globe } from 'iconoir-react'

<Crown color="#C9A84C" width={24} height={24} />
```

---

## 6. FEATHER ICONS — O Clássico

| | |
|---|---|
| **Site** | feathericons.com |
| **Install** | `npm install feather-icons-react` |
| **Icons** | 287 |
| **Estilo** | Outline (24px, 2px stroke) |
| **Licença** | MIT |

```tsx
import FeatherIcon from 'feather-icons-react'

<FeatherIcon icon="camera" size={24} color="#C9A84C" />
```

---

## 7. REMIX ICON — Line + Filled

| | |
|---|---|
| **Site** | remixicon.com |
| **Install** | `npm install @remixicon/react` |
| **Icons** | 3,000+ (free), 300,000+ (total) |
| **Estilos** | Line, Filled |
| **Licença** | Apache 2.0 |

```tsx
import { RiHomeLine, RiHomeFill, RiCrownLine } from '@remixicon/react'

<RiHomeLine size={24} color="#C9A84C" />
<RiCrownLine size={32} />
```

---

## 8. BOOTSTRAP ICONS — Fill-Based

| | |
|---|---|
| **Site** | icons.getbootstrap.com |
| **Install** | `npm install bootstrap-icons` ou `react-bootstrap-icons` |
| **Icons** | 2,000+ |
| **Estilo** | Fill (16x16 grid, sem stroke) |
| **Licença** | MIT |

```tsx
import { CrownFill, Globe2, ShieldFill } from 'react-bootstrap-icons'

<CrownFill className="text-[#C9A84C]" size={24} />
```

---

## 9. MATERIAL SYMBOLS/ICONS

| | |
|---|---|
| **Site** | fonts.google.com/icons |
| **Install** | `npm install @mui/icons-material` |
| **Icons** | 2,500+ |
| **Estilos** | Filled, Outlined, Rounded, Sharp, Two Tone |
| **Licença** | MIT |

```tsx
import HomeIcon from '@mui/icons-material/Home'
import CrownIcon from '@mui/icons-material/EmojiEvents'

<HomeIcon sx={{ color: '#C9A84C', fontSize: 24 }} />
```

---

## 10. FONT AWWARE — Maior Ecossistema

| | |
|---|---|
| **Site** | fontawesome.com |
| **Install** | `npm install @fortawesome/react-fontawesome @fortawesome/free-solid-svg-icons` |
| **Icons** | 2,000+ (free), 26,000+ (pro) |
| **Estilos** | solid, regular, light, thin, duotone, sharp, brands |
| **Licença** | Free (CC BY 4.0) + Pro (pago) |

```tsx
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome'
import { faCrown, faShield, faGlobe } from '@fortawesome/free-solid-svg-icons'

<FontAwesomeIcon icon={faCrown} className="text-[#C9A84C]" size="2x" />
```

---

## 11. SOLAR ICONS — Modern & Premium

| | |
|---|---|
| **Site** | @solar-icons/react |
| **Install** | `npm install @solar-icons/react` |
| **Icons** | 1,000+ |
| **Estilos** | Bold, Linear, Outline, BoldDuotone, LineDuotone, Broken |
| **Licença** | MIT (code), CC BY 4.0 (icons) |

```tsx
import { ArrowUp, Crown, Shield } from '@solar-icons/react'

<ArrowUp size={24} />
<Crown size={32} weight="BoldDuotone" color="#C9A84C" />
// Provider para config global
import { SolarProvider } from '@solar-icons/react'
<SolarProvider value={{ size: 24, color: '#C9A84C' }}>
  <Crown />
</SolarProvider>
```

---

## 12. HUGEICONS — 5,100+ Free

| | |
|---|---|
| **Site** | hugeicons.com |
| **Install** | `npm install @hugeicons/react @hugeicons/core-free-icons` |
| **Icons** | 5,100+ (free), 51,000+ (pro) |
| **Estilos** | Stroke Rounded, etc. (10 styles pro) |
| **Licença** | MIT (free), Pro (pago) |

```tsx
import { HugeiconsIcon } from '@hugeicons/react'
import { SearchIcon } from '@hugeicons/core-free-icons'

<HugeiconsIcon icon={SearchIcon} size={24} color="#C9A84C" />
```

---

## 13. IONICONS — Multi-Platform

| | |
|---|---|
| **Site** | ionic.io/ionicons |
| **Install** | `npm install ionicons` |
| **Icons** | 1,300+ |
| **Estilos** | outline, filled, sharp |
| **Licença** | MIT |

```tsx
import { crown, shield, globe } from 'ionicons/icons'
// Web component: <ion-icon icon={crown} />
```

---

## 14. REACT ICONS — Wrapper Universal

| | |
|---|---|
| **Site** | react-icons.github.io/react-icons |
| **Install** | `npm install react-icons` |
| **Icons** | 200,000+ (todas as libraries) |
| **Licença** | MIT |

```tsx
import { FaCrown, FaShieldAlt } from 'react-icons/fa'         // Font Awesome
import { MdHome } from 'react-icons/md'                        // Material
import { BiGlobe } from 'react-icons/bi'                       // Bootstrap
import { HiStar } from 'react-icons/hi'                        // Heroicons
import { RiSwordLine } from 'react-icons/ri'                   // Remix
import { TbCrown } from 'react-icons/tb'                       // Tabler
// Cada import é tree-shakable
```

---

## 15. TABELA COMPARATIVA — Qual Escolher?

| Biblioteca | Icons | Estilos | Tamanho/ícone | TypeScript | Tree-shake | Melhor Para |
|-----------|-------|---------|----------------|-----------|------------|-------------|
| **Lucide** | 1,800 | 1 (outline) | ~300B | Nativo | Perfeito | **Geral, projectos AILEX** |
| **Phosphor** | 7,000 | 6 | ~400B | Nativo | Perfeito | Máxima variedade de weights |
| **Tabler** | 6,092 | 1 | ~350B | Nativo | Perfeito | Maior conjunto free |
| **Heroicons** | 300 | 3 | ~300B | Nativo | Perfeito | Projetos Tailwind |
| **Solar** | 1,000 | 6 | ~350B | Nativo | Perfeito | UI moderna/premium |
| **Iconoir** | 1,671 | 1 | ~250B | Nativo | Perfeito | Minimal consistente |
| **Remix** | 3,000 | 2 | ~300B | Nativo | Bom | Line + Filled |
| **Font Awesome** | 2,000+ | 7+ | ~500B | Tipos | Bom | Ecossistema massive |
| **Material** | 2,500 | 5 | ~400B | Nativo | Bom | Material Design |
| **React Icons** | 200K+ | Tudo | Variável | Tipos | Parcial | Prototyping rápido |

---

## 16. SVG WORKFLOWS — Ícones Custom

### SVGR — SVG → React Component
```bash
npm install --save-dev @svgr/webpack          # Webpack
npm install --save-dev vite-plugin-svgr        # Vite
```

```tsx
// vite.config.ts
import svgr from 'vite-plugin-svgr'

export default defineConfig({
  plugins: [react(), svgr()],
})

// Uso
import StarIcon from './icons/star.svg?react'
<StarIcon className="w-6 h-6 text-[#C9A84C]" />
```

### unplugin-icons — 200,000+ Icons via Iconify
```bash
npm install -D unplugin-icons @iconify/json
```

```tsx
// vite.config.ts
import Icons from 'unplugin-icons/vite'

export default defineConfig({
  plugins: [
    Icons({ compiler: 'jsx', jsx: 'react' }),
  ],
})

// Uso — importa de qualquer set
import IconCrown from '~icons/lucide/crown'
import IconHome from '~icons/heroicons/home-solid'
import IconSearch from '~icons/carbon/search'
import IconStar from '~icons/ph/star-fill'
import CustomIcon from '~icons/custom/my-icon'  // pasta local

<IconCrown className="w-6 h-6 text-[#C9A84C]" />
```

---

## 17. ANIMATED ICONS

### Lordicon — 43,000+ Animated Icons
```bash
npm install @lordicon/react
```

```tsx
import { Player } from '@lordicon/react'
import scrollDown from './icons/scrollDown.json'  // Lottie JSON

function AnimatedIcon() {
  const playerRef = useRef<Player>(null)

  return (
    <Player
      ref={playerRef}
      icon={scrollDown}
      size={48}
      state="hover-scrollDown"
      colorize="#C9A84C"
      onReady={() => playerRef.current?.playFromBeginning()}
    />
  )
}

// API: play(), pause(), playFromBeginning(), goToFirstFrame(), goToLastFrame()
// Props: icon, size, state, colorize, colors, direction, renderMode, onReady, onComplete
```

### IconScout Animated — 334,000+ Animated Icons
```bash
npm install lottie-react
```

```tsx
import Lottie from 'lottie-react'
import crownAnimation from './animations/crown.json'

<Lottie animationData={crownAnimation} loop className="w-12 h-12" />
```

---

## 18. CUSTOM ICON COMPONENT PATTERN

### Pattern Base (usado no projecto)
```tsx
interface IconProps {
  className?: string;
  size?: number;
  color?: string;
  strokeWidth?: number;
}

export function CrownIcon({ className = 'w-6 h-6' }: IconProps) {
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor"
      strokeWidth="1.2" strokeLinecap="round" strokeLinejoin="round"
      className={className}>
      <path d="M4 18h16M5 16l1-8 4 4 2-6 2 6 4-4 1 8" />
      <circle cx="6" cy="6" r="0.8" />
      <circle cx="12" cy="4" r="0.8" />
      <circle cx="18" cy="6" r="0.8" />
    </svg>
  );
}
```

### Pattern Avançado — Icon Provider
```tsx
import { createContext, useContext } from 'react'

interface IconContextType {
  size: number
  color: string
  strokeWidth: number
  className: string
}

const IconContext = createContext<IconContextType>({
  size: 24,
  color: 'currentColor',
  strokeWidth: 1.5,
  className: '',
})

export const IconProvider = IconContext.Provider

export function useIconProps() {
  return useContext(IconContext)
}

// Uso global
<IconProvider value={{ size: 20, color: '#C9A84C', strokeWidth: 1.2, className: '' }}>
  <App />
</IconProvider>
```

### Design System Icons — Como Linear/Stripe/Vercel Fazem
```tsx
// Abordagem Linear: ícones Lucide-like, 16px, outline, currentColor
// Abordagem Stripe: ícones custom SVG, 20px, stroke 1.5
// Abordagem Vercel: Geist Icons (próprio set), 16-24px

// Ícone wrapper genérico
function Icon({ children, size = 24, className = '' }: {
  children: React.ReactNode
  size?: number
  className?: string
}) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24"
      fill="none" stroke="currentColor" strokeWidth="1.5"
      strokeLinecap="round" strokeLinejoin="round"
      className={className}>
      {children}
    </svg>
  )
}
```

---

# PARTE II — ECOSISTEMA COMPLETO DE LIBRARIES

---

## 19. UI COMPONENT LIBRARIES

### Shadcn/ui — RECOMENDADO
```bash
npx shadcn@latest init
npx shadcn@latest add button card dialog sheet toast
```
- Baseado em Radix UI + Tailwind CSS
- **Não é uma dependência** — copia componentes para o projecto
- Customizável ao nível atómico
- TypeScript nativo

### Radix UI — Headless Primitives
```bash
npm install @radix-ui/react-dialog @radix-ui/react-dropdown-menu @radix-ui/react-tooltip
```
```tsx
import * as Dialog from '@radix-ui/react-dialog'
<Dialog.Root>
  <Dialog.Trigger>Open</Dialog.Trigger>
  <Dialog.Content>
    <Dialog.Title>Title</Dialog.Title>
    <Dialog.Description>Description</Dialog.Description>
  </Dialog.Content>
</Dialog.Root>
```

### Headless UI — By Tailwind Labs
```bash
npm install @headlessui/react
```
```tsx
import { Dialog, Menu, Popover, Tab, Switch, Listbox } from '@headlessui/react'
<Menu>
  <Menu.Button>Options</Menu.Button>
  <Menu.Items>
    <Menu.Item>{({ active }) => <button className={active ? 'bg-blue-500' : ''}>Edit</button>}</Menu.Item>
  </Menu.Items>
</Menu>
```

### Ark UI
```bash
npm install @ark-ui/react
```
- Headless, WAI-ARIA compliant, framework-agnostic

### Mantine — Full-Featured
```bash
npm install @mantine/core @mantine/hooks
```
- 100+ components, 50+ hooks, form management

---

## 20. TAILWIND CSS UTILITIES

```bash
npm install tailwind-merge clsx class-variance-authority
```

```tsx
import { twMerge } from 'tailwind-merge'
import { clsx } from 'clsx'
import { cva } from 'class-variance-authority'

// twMerge — resolve conflitos Tailwind
const className = twMerge('px-2 py-1 px-4')  // → 'py-1 px-4'

// clsx — merge condicional
const className = clsx('base', { active: isActive, disabled })

// cva — variant components
const button = cva('rounded-lg font-medium', {
  variants: {
    intent: {
      primary: 'bg-[#C9A84C] text-black',
      secondary: 'bg-transparent border border-[#C9A84C] text-[#C9A84C]',
    },
    size: {
      sm: 'px-3 py-1.5 text-sm',
      lg: 'px-6 py-3 text-base',
    },
  },
  defaultVariants: { intent: 'primary', size: 'sm' },
})
<button className={button({ intent: 'secondary', size: 'lg' })} />

// tailwind-animate — animações pré-definidas
npm install tailwindcss-animate
// Adiciona classes: animate-in, fade-in, slide-in-from-top, etc.
```

---

## 21. ANIMATION

### Framer Motion — Principal
```bash
npm install framer-motion
```
```tsx
import { motion, AnimatePresence, useInView } from 'framer-motion'

<motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ duration: 0.5 }} />
<AnimatePresence mode="wait">
  <motion.div key={id} exit={{ opacity: 0 }} />
</AnimatePresence>
```

### GSAP — Timeline & ScrollTrigger
```bash
npm install gsap
```
```tsx
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
gsap.registerPlugin(ScrollTrigger)

useEffect(() => {
  gsap.from(ref.current, {
    scrollTrigger: { trigger: ref.current, start: 'top 80%' },
    opacity: 0, y: 50, duration: 1,
  })
}, [])
```

### React Spring — Physics-based
```bash
npm install @react-spring/web
```
```tsx
import { useSpring, animated } from '@react-spring/web'
const [springs, api] = useSpring(() => ({ opacity: 0, y: 50 }))
<animated.div style={springs} />
```

### Motion One — Lightweight
```bash
npm install motion
```
```tsx
import { animate } from 'motion'
animate(ref.current, { opacity: 1 }, { duration: 0.5 })
```

### Lottie — Animated SVG/JSON
```bash
npm install lottie-react
```
```tsx
import Lottie from 'lottie-react'
<Lottie animationData={data} loop />
```

### Rive — Interactive Animations
```bash
npm install @rive-app/react-canvas
```
```tsx
import { useRive, useStateMachineInput } from '@rive-app/react-canvas'
const { rive, RiveComponent } = useRive({ src: '/animation.riv', autoplay: true })
<RiveComponent />
```

---

## 22. 3D / WEBGL

### Three.js + React Three Fiber + Drei
```bash
npm install three @react-three/fiber @react-three/drei
```
```tsx
import { Canvas } from '@react-three/fiber'
import { OrbitControls, Float, Text3D, Center } from '@react-three/drei'

<Canvas>
  <ambientLight intensity={0.5} />
  <directionalLight position={[10, 10, 5]} />
  <Float speed={2} rotationIntensity={1} floatIntensity={2}>
    <mesh>
      <torusGeometry args={[1, 0.3, 16, 32]} />
      <meshStandardMaterial color="#C9A84C" metalness={0.8} roughness={0.2} />
    </mesh>
  </Float>
  <OrbitControls enableZoom={false} autoRotate />
</Canvas>
```

---

## 23. SMOOTH SCROLL

### Lenis — Modern Smooth Scroll
```bash
npm install lenis
```
```tsx
import Lenis from 'lenis'

const lenis = new Lenis({
  duration: 1.2,
  easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)),
  smoothWheel: true,
})

function raf(time: number) {
  lenis.raf(time)
  requestAnimationFrame(raf)
}
requestAnimationFrame(raf)
```

---

## 24. FORMS & VALIDATION

### React Hook Form + Zod
```bash
npm install react-hook-form zod @hookform/resolvers
```
```tsx
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'

const schema = z.object({
  name: z.string().min(2, 'Name required'),
  email: z.string().email('Invalid email'),
})

const { register, handleSubmit, formState: { errors } } = useForm({
  resolver: zodResolver(schema),
})

<form onSubmit={handleSubmit(onSubmit)}>
  <input {...register('name')} />
  {errors.name && <span>{errors.name.message}</span>}
</form>
```

---

## 25. STATE MANAGEMENT

### Zustand — Simples e Poderoso
```bash
npm install zustand
```
```tsx
import { create } from 'zustand'

const useStore = create((set) => ({
  user: null,
  setUser: (user) => set({ user }),
  theme: 'dark',
  toggleTheme: () => set((s) => ({ theme: s.theme === 'dark' ? 'light' : 'dark' })),
}))
```

### Jotai — Atomic State
```bash
npm install jotai
```
```tsx
import { atom, useAtom } from 'jotai'
const userAtom = atom(null)
const [user, setUser] = useAtom(userAtom)
```

### TanStack Query — Server State
```bash
npm install @tanstack/react-query
```
```tsx
import { useQuery } from '@tanstack/react-query'
const { data, isLoading } = useQuery({
  queryKey: ['users'],
  queryFn: () => fetch('/api/users').then(r => r.json()),
})
```

---

## 26. CHARTS & DATA VIZ

### Recharts — React-native Charts
```bash
npm install recharts
```
```tsx
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts'

<ResponsiveContainer width="100%" height={300}>
  <LineChart data={data}>
    <XAxis dataKey="name" stroke="#6b7280" />
    <YAxis stroke="#6b7280" />
    <Tooltip />
    <Line type="monotone" dataKey="value" stroke="#C9A84C" strokeWidth={2} />
  </LineChart>
</ResponsiveContainer>
```

### Tremor — Tailwind-native Charts
```bash
npm install @tremor/react
```
- Charts construídos sobre Tailwind, prontos para dashboards

---

## 27. DATA TABLES

### TanStack Table — Headless Table
```bash
npm install @tanstack/react-table
```
```tsx
import { useReactTable, getCoreRowModel, flexRender } from '@tanstack/react-table'

const table = useReactTable({
  data, columns, getCoreRowModel: getCoreRowModel(),
})
<table>
  <thead>{table.getHeaderGroups().map(hg => (
    <tr key={hg.id}>{hg.headers.map(h => (
      <th key={h.id}>{flexRender(h.column.columnDef.header, h.getContext())}</th>
    ))}</tr>
  ))}</thead>
  <tbody>{table.getRowModel().rows.map(row => (
    <tr key={row.id}>{row.getVisibleCells().map(cell => (
      <td key={cell.id}>{flexRender(cell.column.columnDef.cell, cell.getContext())}</td>
    ))}</tr>
  ))}</tbody>
</table>
```

---

## 28. DATE

### date-fns — Modular & Lightweight
```bash
npm install date-fns
```
```tsx
import { format, parseISO, differenceInDays, addDays } from 'date-fns'
import { ptBR } from 'date-fns/locale'

format(new Date(), "dd 'de' MMMM 'de' yyyy", { locale: ptBR })
// → "02 de maio de 2026"
```

### Day.js — Moment.js Alternative
```bash
npm install dayjs
```
```tsx
import dayjs from 'dayjs'
dayjs().format('DD/MM/YYYY')
```

---

## 29. NOTIFICATIONS

### Sonner — Beautiful Toasts
```bash
npm install sonner
```
```tsx
import { toast } from 'sonner'

toast.success('Perfil actualizado')
toast.error('Erro ao guardar')
toast.promise(saveData(), { loading: 'A guardar...', success: 'Guardado!', error: 'Erro' })
```

### React Hot Toast
```bash
npm install react-hot-toast
```
```tsx
import toast from 'react-hot-toast'
toast.success('Done!')
```

---

## 30. DRAG & DROP

### dnd-kit — Modern DnD
```bash
npm install @dnd-kit/core @dnd-kit/sortable @dnd-kit/utilities
```
```tsx
import { DndContext, closestCenter } from '@dnd-kit/core'
import { SortableContext, useSortable, verticalListSortingStrategy } from '@dnd-kit/sortable'
import { CSS } from '@dnd-kit/utilities'

function SortableItem({ id, children }) {
  const { attributes, listeners, setNodeRef, transform, transition } = useSortable({ id })
  const style = { transform: CSS.Transform.toString(transform), transition }
  return <div ref={setNodeRef} style={style} {...attributes} {...listeners}>{children}</div>
}
```

---

## 31. VIRTUALIZATION

### TanStack Virtual
```bash
npm install @tanstack/react-virtual
```
```tsx
import { useVirtualizer } from '@tanstack/react-virtual'

const virtualizer = useVirtualizer({
  count: items.length,
  getScrollElement: () => parentRef.current,
  estimateSize: () => 48,
})
```

---

## 32. AUDIO / VIDEO

### Howler.js — Audio
```bash
npm install howler
```
```tsx
import { Howl } from 'howler'
const sound = new Howl({ src: ['/audio.mp3'] })
sound.play()
```

### Video.js / Plyr — Video Players
```bash
npm install plyr-react
```

---

## 33. MAPS

### Mapbox GL — Premium Maps
```bash
npm install mapbox-gl react-map-gl
```

### Leaflet — Open Source Maps
```bash
npm install react-leaflet leaflet
```

---

## 34. COLOR

### chroma-js — Color Manipulation
```bash
npm install chroma-js
```
```tsx
import chroma from 'chroma-js'
chroma('#C9A84C').alpha(0.5).css()          // rgba with 50% opacity
chroma.scale(['#C9A84C', '#8B6914']).colors(5)  // 5-step gradient
chroma.mix('#C9A84C', '#2D1B4E', 0.5).hex()    // blend colors
```

---

## 35. MICRO-INTERACTIONS

### use-gesture — Gesture Handling
```bash
npm install @use-gesture/react
```
```tsx
import { useDrag, useHover, usePinch } from '@use-gesture/react'

const bind = useDrag(({ movement: [mx, my] }) => {
  // handle drag
})
<div {...bind()} />
```

---

## 36. TESTING

### Vitest + Testing Library
```bash
npm install -D vitest @testing-library/react @testing-library/jest-dom
```
```tsx
import { render, screen } from '@testing-library/react'
import { describe, it, expect } from 'vitest'

describe('Component', () => {
  it('renders', () => {
    render(<MyComponent />)
    expect(screen.getByText('Hello')).toBeInTheDocument()
  })
})
```

---

## 37. PDF

### react-pdf
```bash
npm install react-pdf
```
```tsx
import { Document, Page, pdfjs } from 'react-pdf'
pdfjs.GlobalWorkerOptions.workerSrc = `//cdnjs.cloudflare.com/ajax/libs/pdf.js/${pdfjs.version}/pdf.worker.min.js`
<Document file="/doc.pdf"><Page pageNumber={1} /></Document>
```

---

## 38. TYPOGRAPHY

### @fontsource — Self-hosted Fonts
```bash
npm install @fontsource/playfair-display @fontsource/inter
```
```tsx
import '@fontsource/playfair-display/400.css'
import '@fontsource/playfair-display/700.css'
import '@fontsource/inter/400.css'
import '@fontsource/inter/600.css'
```

---

## 39. RECOMENDAÇÕES AILEX — Stack Principal

| Categoria | Library | Razão |
|-----------|---------|-------|
| **Icons** | Lucide React | Tree-shake, TS, 1,800+ icons, ~300B/ícone |
| **Icons custom** | SVGR (vite-plugin-svgr) | SVG → React automático |
| **Icons universal** | unplugin-icons | 200K+ icons, qualquer set |
| **UI Components** | Shadcn/ui + Radix UI | Copy-paste, sem lock-in |
| **Tailwind utils** | tailwind-merge + clsx + cva | Merge seguro + variants |
| **Animation** | Framer Motion + GSAP | FM para UI, GSAP para scroll/timeline |
| **3D** | React Three Fiber + Drei | Declarative Three.js |
| **Scroll** | Lenis | Smooth scroll moderno |
| **Forms** | React Hook Form + Zod | Performance + validação type-safe |
| **State** | Zustand + TanStack Query | Local state + server state |
| **Charts** | Recharts ou Tremor | React-native |
| **Tables** | TanStack Table | Headless, flexible |
| **Date** | date-fns | Modular, tree-shakeable |
| **Toast** | Sonner | Beautiful, zero config |
| **DnD** | dnd-kit | Accessible, performant |
| **Color** | chroma-js | Manipulação avançada |
| **Gesture** | use-gesture | Drag, pinch, hover |
| **Font** | @fontsource | Self-hosted, sem CDN dependency |

---

*Fontes: Lucide, Heroicons, Phosphor, Tabler, Iconoir, Feather, Remix Icon, Bootstrap Icons, Material, Font Awesome, Ionicons, Solar, Hugeicons, React Icons, SVGR, unplugin-icons, Lordicon, IconScout, Shadcn/ui, Radix UI, Headless UI, Framer Motion, GSAP, React Three Fiber, Lenis, React Hook Form, Zod, Zustand, TanStack Query, Recharts, Tremor, TanStack Table, date-fns, Sonner, dnd-kit, chroma-js, use-gesture — Pesquisa Maio 2026*

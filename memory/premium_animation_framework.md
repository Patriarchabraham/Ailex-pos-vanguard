---
name: Premium Animation Framework v2.0 (2024-2026)
description: Comprehensive research-based animation & effect framework organized by 10 categories. Feeds into permanent UI framework.
type: reference
originSessionId: f65b6ee6-7187-4c49-af68-c56676c11013
---

# PREMIUM ANIMATION & EFFECT FRAMEWORK (2024-2026)

Research sources: Framer Motion docs, GSAP ScrollTrigger/Easing docs, React Three Fiber + Drei, Book of Shaders (Random/Noise/FBM), React Spring, Lenis Smooth Scroll, Awwwards 2024-2026 winners analysis (Lando Norris, Messenger, Igloo Inc, Cartier, Terminal Industries, etc.), CSS Design Awards, FWA.

---

## 1. PAGE TRANSITIONS

### Visual Effect
Smooth, cinematic transitions between pages or sections. Elements morph, slide, clip, or dissolve. Full-screen wipe, shared-element transitions, staggered exits/entrances. Premium sites treat navigation as a continuous experience, never a hard cut.

### Library/Dependency
```
motion (formerly framer-motion)  # Primary: AnimatePresence + layout animations
                                 # BREAKING: npm install motion (not framer-motion)
                                 # Import: from "motion/react" (not "framer-motion")
@react-spring/web             # Alternative: spring-physics transitions
gsap (v3.12+)                 # Timeline-based transitions with Barba.js
barba.js                      # PJAX page transitions (pairs with GSAP)
lenis                         # Smooth scroll maintained across transitions
```

### Exact Code Pattern — Motion (formerly Framer Motion)

```jsx
// App-level page transition wrapper
import { AnimatePresence, motion } from 'motion/react'

// Wrap routes with AnimatePresence for enter/exit
<AnimatePresence mode="wait">
  <motion.div
    key={pathname}
    initial={{ opacity: 0, y: 20 }}
    animate={{ opacity: 1, y: 0 }}
    exit={{ opacity: 0, y: -20 }}
    transition={{ duration: 0.4, ease: [0.25, 0.46, 0.45, 0.94] }}
  >
    <Route component />
  </motion.div>
</AnimatePresence>

// Clip-path reveal transition (premium wipe effect)
const pageVariants = {
  initial: { clipPath: 'circle(0% at 50% 50%)', opacity: 0 },
  animate: {
    clipPath: 'circle(150% at 50% 50%)',
    opacity: 1,
    transition: { duration: 0.8, ease: [0.25, 0.46, 0.45, 0.94] }
  },
  exit: {
    clipPath: 'circle(0% at 50% 50%)',
    opacity: 0,
    transition: { duration: 0.5 }
  }
}

// Shared layout transitions (elements morph between pages)
<motion.div layoutId="hero-image">
  <img src={image} />
</motion.div>

// Staggered children orchestration
const containerVariants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: { when: "beforeChildren", staggerChildren: 0.08 }
  },
  exit: {
    opacity: 0,
    transition: { when: "afterChildren", staggerChildren: 0.05 }
  }
}

const itemVariants = {
  hidden: { opacity: 0, y: 30 },
  visible: { opacity: 1, y: 0, transition: { duration: 0.5 } },
  exit: { opacity: 0, y: -20 }
}
```

### Exact Code Pattern — GSAP + Barba.js

```js
// GSAP timeline transition with Barba.js
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'

barba.init({
  transitions: [{
    name: 'premium-transition',
    leave(data) {
      return gsap.to(data.current.container, {
        opacity: 0,
        y: -40,
        duration: 0.5,
        ease: 'power3.inOut'
      })
    },
    enter(data) {
      return gsap.from(data.next.container, {
        opacity: 0,
        y: 40,
        duration: 0.6,
        ease: 'power3.out'
      })
    }
  }]
})
```

### Performance Considerations
- Use GPU-accelerated properties only: `transform`, `opacity`, `clipPath`, `filter`
- Framer Motion auto-manages `will-change` property
- Avoid animating `width`, `height`, `top`, `left` — use `scale`, `x`, `y` instead
- `AnimatePresence mode="wait"` ensures exit completes before enter (prevents overlap jank)
- Keep transition duration under 600ms for perceived responsiveness
- Use `layoutId` sparingly — shared layout animations trigger FLIP calculations on every frame
- Preload next-page assets during exit animation to eliminate loading flash

### Luxury/Premium Context Usage
- Cartier Watches & Wonders 2025: Circle clip-path reveal transitions between watch collections
- Messenger (SOTY 2025): Smooth Locomotive Scroll transitions with GSAP timeline sequencing
- Lando Norris (SOTY 2025): Gesture-triggered transitions with parallax depth layers
- Premium rule: Transitions should feel like turning a page in a coffee-table book — smooth, weighted, purposeful

---

## 2. SCROLL EFFECTS

### Visual Effect
Elements reveal, transform, parallax, pin, snap, and morph as the user scrolls. Scroll-linked progress indicators, horizontal scroll sections within vertical scroll, sticky pinned sections that animate in-place, velocity-responsive effects. The gold standard for premium web experience.

### Library/Dependency
```
gsap (v3.12+) + ScrollTrigger plugin    # Primary scroll animation engine
lenis                                    # Smooth scroll (by Darkroom Engineering)
motion (useScroll, useTransform)  # React-native scroll linking (from "motion/react")
@studio-freight/lenis                   # Alternative package name
locomotive-scroll                        # Smooth scroll + parallax (older, still used)
```

### Exact Code Pattern — GSAP ScrollTrigger

```js
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
gsap.registerPlugin(ScrollTrigger)

// Basic scroll-triggered reveal
gsap.from('.element', {
  opacity: 0,
  y: 60,
  duration: 1,
  ease: 'power3.out',
  scrollTrigger: {
    trigger: '.element',
    start: 'top 85%',       // when top of element hits 85% of viewport
    end: 'top 20%',         // animation completes when element at 20%
    toggleActions: 'play none none reverse'
  }
})

// Scrub-linked animation (tied to scroll position)
gsap.to('.hero-image', {
  scale: 1.3,
  opacity: 0,
  ease: 'none',
  scrollTrigger: {
    trigger: '.hero',
    start: 'top top',
    end: 'bottom top',
    scrub: 0.5,             // 0.5s smoothing lag
    pin: false
  }
})

// Pinned section with sequenced animation
ScrollTrigger.create({
  trigger: '.pinned-section',
  start: 'top top',
  end: '+=1500',            // 1500px of scroll distance while pinned
  pin: true,
  animation: gsap.timeline()
    .from('.step-1', { opacity: 0, y: 40 })
    .to('.step-1', { opacity: 0, y: -40 })
    .from('.step-2', { opacity: 0, y: 40 })
    .to('.step-2', { opacity: 0, y: -40 })
    .from('.step-3', { opacity: 0, y: 40 }),
  scrub: 1
})

// Staggered batch reveal for grid items
ScrollTrigger.batch('.card', {
  onEnter: (elements) => {
    gsap.from(elements, {
      opacity: 0,
      y: 40,
      stagger: 0.1,
      duration: 0.6,
      ease: 'power2.out'
    })
  },
  start: 'top 90%',
  once: true
})

// Horizontal scroll within vertical page
const sections = gsap.utils.toArray('.horizontal-panel')
gsap.to(sections, {
  xPercent: -100 * (sections.length - 1),
  ease: 'none',
  scrollTrigger: {
    trigger: '.horizontal-wrapper',
    pin: true,
    scrub: 1,
    end: () => '+=' + document.querySelector('.horizontal-wrapper').offsetWidth
  }
})

// Scroll snap
ScrollTrigger.create({
  trigger: '.snap-section',
  start: 'top top',
  end: 'bottom top',
  snap: {
    snapTo: 1 / 3,        // snap to 4 positions (0, 0.33, 0.66, 1)
    duration: 0.3,
    directional: true
  }
})
```

### Exact Code Pattern — Lenis + GSAP Integration

```js
import Lenis from 'lenis'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'

const lenis = new Lenis({
  duration: 1.2,          // scroll duration
  lerp: 0.1,              // smoothing factor (lower = smoother)
  easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)), // exponential easing
  orientation: 'vertical',
  infinite: false
})

// Sync Lenis with GSAP ScrollTrigger
lenis.on('scroll', ScrollTrigger.update)
gsap.ticker.add((time) => { lenis.raf(time * 1000) })
gsap.ticker.lagSmoothing(0)

// Lenis React integration
import { ReactLenis } from 'lenis/react'
function App() {
  return (
    <ReactLenis root options={{ duration: 1.2, lerp: 0.1 }}>
      <PageContent />
    </ReactLenis>
  )
}
```

### Exact Code Pattern — Framer Motion Scroll

```jsx
import { motion, useScroll, useTransform, useSpring } from 'framer-motion'

function ParallaxSection() {
  const ref = useRef(null)
  const { scrollYProgress } = useScroll({
    target: ref,
    offset: ['start end', 'end start']
  })

  // Transform scroll progress to pixel values
  const y = useTransform(scrollYProgress, [0, 1], [100, -100])
  const opacity = useTransform(scrollYProgress, [0, 0.3, 0.7, 1], [0, 1, 1, 0])
  const scale = useTransform(scrollYProgress, [0, 0.5], [1.2, 1])

  // Spring-smoothed value
  const smoothY = useSpring(y, { stiffness: 100, damping: 30 })

  return (
    <section ref={ref}>
      <motion.div style={{ y: smoothY, opacity, scale }}>
        <ParallaxContent />
      </motion.div>
    </section>
  )
}

// Scroll-linked progress bar
function ScrollProgress() {
  const { scrollYProgress } = useScroll()
  const scaleX = useSpring(scrollYProgress, { stiffness: 100, damping: 30 })

  return <motion.div className="progress-bar" style={{ scaleX }} />
}
```

### Performance Considerations
- Always use `scrub` with a value (0.5-1) instead of `true` for smoother results
- `ScrollTrigger.batch()` is far more performant than individual triggers for grids
- Use `once: true` for one-time reveal animations (frees ScrollTrigger listeners)
- Lenis `lerp: 0.1` provides smooth feel without excessive lag
- Pin sections sparingly — each pinned section extends virtual scroll height
- Debounce resize events that recalculate ScrollTrigger positions
- Use `invalidateOnRefresh: true` for dynamic content
- `gsap.ticker.lagSmoothing(0)` prevents animation jumps on frame drops

### Luxury/Premium Context Usage
- Cartier: Scroll-driven watch rotation and feature reveal, each scroll step reveals intricate detail
- Lando Norris: Multi-layer parallax with depth — foreground moves faster than mid/background
- GQ & AP The Extraordinary Lab: Cinematic scroll storytelling with pinned video sections
- The Renaissance Edition: Bold serif typography reveals word-by-word on scroll
- Premium rule: Scroll should feel like unwrapping a luxury product — each layer more beautiful than the last

---

## 3. 3D BACKGROUNDS

### Visual Effect
Immersive 3D environments as page backgrounds. Animated meshes, distorted spheres, reflective surfaces, particle clouds, generative landscapes. Creates depth and spatial presence that 2D cannot match. The hero section of 2025-2026 award winners.

### Library/Dependency
```
three (v0.160+)                          # Core 3D engine
@react-three/fiber                       # React renderer for Three.js
@react-three/drei                        # Helpers: Float, MeshDistortMaterial, MeshReflectorMaterial,
                                         #   Sparkles, Cloud, Stars, Environment, Caustics, ScrollControls
@react-three/postprocessing              # Bloom, ChromaticAberration, Noise, Vignette
framer-motion-3d                         # Framer Motion for R3F components
```

### Exact Code Pattern — R3F Premium Background

```jsx
import { Canvas, useFrame } from '@react-three/fiber'
import { Float, MeshDistortMaterial, Environment, Sparkles, AdaptiveDpr } from '@react-three/drei'
import { EffectComposer, Bloom, ChromaticAberration } from '@react-three/postprocessing'

function LuxuryBackground() {
  return (
    <div className="fixed inset-0 -z-10">
      <Canvas
        camera={{ position: [0, 0, 5], fov: 45 }}
        dpr={[1, 2]}
        gl={{ antialias: true, alpha: true }}
      >
        <AdaptiveDpr pixelated />
        <ambientLight intensity={0.3} />
        <directionalLight position={[5, 5, 5]} intensity={0.8} />

        {/* Distorted reflective sphere */}
        <Float speed={1.5} rotationIntensity={0.5} floatIntensity={0.5}>
          <mesh scale={2}>
            <sphereGeometry args={[1, 64, 64]} />
            <MeshDistortMaterial
              color="#1a1a2e"
              envMapIntensity={0.4}
              roughness={0.2}
              metalness={0.9}
              distort={0.3}
              speed={2}
            />
          </mesh>
        </Float>

        {/* Ambient particles */}
        <Sparkles
          count={50}
          scale={8}
          size={2}
          speed={0.4}
          color="#FFD700"
        />

        {/* Environment lighting */}
        <Environment preset="night" />

        {/* Post-processing */}
        <EffectComposer>
          <Bloom
            luminanceThreshold={0.8}
            luminanceSmoothing={0.5}
            intensity={0.5}
          />
        </EffectComposer>
      </Canvas>
    </div>
  )
}

// Animated organic blob background
function AnimatedBlob() {
  const meshRef = useRef()
  useFrame((state) => {
    meshRef.current.rotation.x = Math.sin(state.clock.elapsedTime * 0.3) * 0.2
    meshRef.current.rotation.y = Math.cos(state.clock.elapsedTime * 0.2) * 0.2
  })

  return (
    <Float speed={2} rotationIntensity={0.3} floatIntensity={0.5}>
      <mesh ref={meshRef} scale={2.5}>
        <sphereGeometry args={[1, 128, 128]} />
        <MeshDistortMaterial
          color="#0a1628"
          roughness={0.1}
          metalness={1}
          distort={0.4}
          speed={3}
        />
      </mesh>
    </Float>
  )
}
```

### Exact Code Pattern — WebGL Shader Background

```jsx
// Custom GLSL shader material for organic gradient background
import { shaderMaterial } from '@react-three/drei'
import { extend } from '@react-three/fiber'

const GradientShaderMaterial = shaderMaterial(
  {
    uTime: 0,
    uColor1: new THREE.Color('#010610'),
    uColor2: new THREE.Color('#0a1628'),
    uColor3: new THREE.Color('#1a0a2e')
  },
  // Vertex shader
  `
    varying vec2 vUv;
    void main() {
      vUv = uv;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  // Fragment shader — FBM noise gradient
  `
    uniform float uTime;
    uniform vec3 uColor1;
    uniform vec3 uColor2;
    uniform vec3 uColor3;
    varying vec2 vUv;

    // Simplex noise (Book of Shaders pattern)
    vec3 mod289(vec3 x) { return x - floor(x * (1.0 / 289.0)) * 289.0; }
    vec2 mod289(vec2 x) { return x - floor(x * (1.0 / 289.0)) * 289.0; }
    vec3 permute(vec3 x) { return mod289(((x*34.0)+1.0)*x); }

    float snoise(vec2 v) {
      const vec4 C = vec4(0.211324865405187, 0.366025403784439,
                         -0.577350269189626, 0.024390243902439);
      vec2 i  = floor(v + dot(v, C.yy));
      vec2 x0 = v - i + dot(i, C.xx);
      vec2 i1 = (x0.x > x0.y) ? vec2(1.0, 0.0) : vec2(0.0, 1.0);
      vec4 x12 = x0.xyxy + C.xxzz;
      x12.xy -= i1;
      i = mod289(i);
      vec3 p = permute(permute(i.y + vec3(0.0, i1.y, 1.0))
            + i.x + vec3(0.0, i1.x, 1.0));
      vec3 m = max(0.5 - vec3(dot(x0,x0), dot(x12.xy,x12.xy),
            dot(x12.zw,x12.zw)), 0.0);
      m = m*m; m = m*m;
      vec3 x = 2.0 * fract(p * C.www) - 1.0;
      vec3 h = abs(x) - 0.5;
      vec3 ox = floor(x + 0.5);
      vec3 a0 = x - ox;
      m *= 1.79284291400159 - 0.85373472095314 * (a0*a0 + h*h);
      vec3 g;
      g.x = a0.x * x0.x + h.x * x0.y;
      g.yz = a0.yz * x12.xz + h.yz * x12.yw;
      return 130.0 * dot(m, g);
    }

    // FBM for organic movement
    float fbm(vec2 p) {
      float value = 0.0;
      float amplitude = 0.5;
      float frequency = 1.0;
      for (int i = 0; i < 6; i++) {
        value += amplitude * snoise(p * frequency);
        frequency *= 2.0;   // lacunarity
        amplitude *= 0.5;   // gain
      }
      return value;
    }

    void main() {
      vec2 uv = vUv;
      float t = uTime * 0.15;

      // Domain warping for organic flow
      float n1 = fbm(uv * 2.0 + t);
      float n2 = fbm(uv * 2.0 + n1 + t * 0.5);
      float n3 = fbm(uv * 2.0 + n2);

      vec3 color = mix(uColor1, uColor2, smoothstep(-0.5, 0.5, n2));
      color = mix(color, uColor3, smoothstep(-0.3, 0.7, n3));

      gl_FragColor = vec4(color, 1.0);
    }
  `
)

extend({ GradientShaderMaterial })
```

### Performance Considerations
- Use `<AdaptiveDpr pixelated />` to auto-adjust resolution based on GPU capability
- `<PerformanceMonitor>` from drei to dynamically reduce quality on low-end devices
- Limit sphere geometry segments (64-128 max for hero spheres)
- Post-processing is expensive — limit to 1-2 effects (Bloom + one other)
- Use `dpr={[1, 2]}` to cap pixel ratio on Retina displays
- Avoid per-vertex animations in JavaScript — do them in shaders via `uTime`
- Static environments should use `frameloop="demand"` instead of continuous rendering
- Use `instancedMesh` for repeated geometries (particles, objects)

### Luxury/Premium Context Usage
- Igloo Inc (SOTY 2024): Full WebGL immersive experience with custom GLSL shaders
- Terminal Industries: Full-screen 3D industrial landscapes, interactive camera
- Cartier Watches & Wonders: 3D watch configurator with reflective materials
- Mindmarket: 3D marketplace data visualization
- Premium rule: 3D backgrounds should enhance atmosphere, not distract. Subtlety over spectacle.

---

## 4. MICRO-INTERACTIONS

### Visual Effect
Small, delightful responses to user actions. Button ripples, toggle animations, notification toasts, input focus states, checkbox animations, card flips, success/error state transitions. Each micro-second of feedback is polished.

### Library/Dependency
```
framer-motion              # Primary: whileHover, whileTap, whileFocus
@react-spring/web          # Alternative: spring-physics micro-animations
framer-motion-3d           # 3D micro-interactions in R3F scenes
```

### Exact Code Pattern

```jsx
// Premium button with hover, tap, and focus states
<motion.button
  whileHover={{
    scale: 1.02,
    boxShadow: '0 0 30px rgba(255, 215, 0, 0.3)',
    transition: { type: 'spring', stiffness: 400, damping: 17 }
  }}
  whileTap={{ scale: 0.98 }}
  whileFocus={{
    boxShadow: '0 0 0 3px rgba(255, 215, 0, 0.5)',
    transition: { duration: 0.2 }
  }}
  className="btn-gold"
>
  Explore Collection
</motion.button>

// Magnetic button (cursor attraction)
function MagneticButton({ children }) {
  const ref = useRef(null)
  const x = useMotionValue(0)
  const y = useMotionValue(0)

  const springX = useSpring(x, { stiffness: 150, damping: 15 })
  const springY = useSpring(y, { stiffness: 150, damping: 15 })

  const handleMouse = (e) => {
    const rect = ref.current.getBoundingClientRect()
    const centerX = rect.left + rect.width / 2
    const centerY = rect.top + rect.height / 2
    x.set((e.clientX - centerX) * 0.3)
    y.set((e.clientY - centerY) * 0.3)
  }

  const handleLeave = () => { x.set(0); y.set(0) }

  return (
    <motion.button
      ref={ref}
      style={{ x: springX, y: springY }}
      onMouseMove={handleMouse}
      onMouseLeave={handleLeave}
      whileTap={{ scale: 0.95 }}
    >
      {children}
    </motion.button>
  )
}

// Toast notification animation
<AnimatePresence>
  {toast.visible && (
    <motion.div
      initial={{ opacity: 0, y: 50, scale: 0.9 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      exit={{ opacity: 0, x: 100, scale: 0.9 }}
      transition={{ type: 'spring', stiffness: 300, damping: 25 }}
    >
      {toast.message}
    </motion.div>
  )}
</AnimatePresence>

// SVG icon micro-interaction (heart toggle)
function AnimatedIcon({ isActive }) {
  return (
    <motion.svg viewBox="0 0 24 24" animate={isActive ? 'active' : 'inactive'}>
      <motion.path
        d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"
        variants={{
          active: { fill: '#FFD700', scale: 1.1 },
          inactive: { fill: 'transparent', scale: 1 }
        }}
        transition={{ type: 'spring', stiffness: 500, damping: 15 }}
      />
    </motion.svg>
  )
}

// React Spring alternative — spring-physics toggle
import { useSpring, animated } from '@react-spring/web'

function SpringToggle({ isOn }) {
  const styles = useSpring({
    transform: isOn ? 'translateX(24px)' : 'translateX(0px)',
    background: isOn ? '#FFD700' : '#333',
    config: { tension: 300, friction: 20 }
  })
  return (
    <animated.div className="toggle-track" style={{ background: styles.background }}>
      <animated.div className="toggle-thumb" style={{ transform: styles.transform }} />
    </animated.div>
  )
}
```

### Performance Considerations
- Use `type: 'spring'` for micro-interactions — spring physics feels more natural than duration-based easing
- `whileHover`/`whileTap`/`whileFocus` are GPU-optimized by Framer Motion
- Keep `stiffness: 300-500` and `damping: 15-25` for snappy micro-interaction springs
- Avoid running JS logic during animation frames — pre-calculate positions
- Use `will-change: transform` sparingly (Framer Motion manages this automatically)
- Limit concurrent micro-interactions to prevent jank on mobile

### Luxury/Premium Context Usage
- Every Awwwards winner has polished micro-interactions as baseline
- Messenger: Every button, toggle, and input has custom spring-physics feedback
- Ponpon Mania: Physics-based playful interactions on all elements
- Premium rule: Micro-interactions are the difference between "good" and "exceptional." Every hover state matters.

---

## 5. LOADING EFFECTS

### Visual Effect
Creative preloaders that are part of the brand experience. Progress bars with smooth easing, logo reveals, morphing shapes, counting animations, staggered reveals after load complete. Premium sites treat loading as design, not a technical necessity.

### Library/Dependency
```
framer-motion              # AnimatePresence for enter/exit of loader
gsap                       # Timeline-based loading animations
three / @react-three/fiber # 3D loading animations
```

### Exact Code Pattern

```jsx
// Premium loading screen with progress and reveal
function LoadingScreen({ isLoading }) {
  const [progress, setProgress] = useState(0)

  useEffect(() => {
    // Simulate or track actual loading progress
    const timer = setInterval(() => {
      setProgress(prev => {
        if (prev >= 100) { clearInterval(timer); return 100 }
        return prev + Math.random() * 15
      })
    }, 100)
    return () => clearInterval(timer)
  }, [])

  return (
    <AnimatePresence>
      {isLoading && (
        <motion.div
          className="fixed inset-0 z-50 flex items-center justify-center bg-[#010610]"
          exit={{ opacity: 0, scale: 1.1 }}
          transition={{ duration: 0.8, ease: [0.25, 0.46, 0.45, 0.94] }}
        >
          {/* Logo reveal */}
          <motion.div
            initial={{ opacity: 0, scale: 0.8 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.6 }}
            className="flex flex-col items-center gap-8"
          >
            {/* Animated logo */}
            <motion.div
              animate={{ rotateY: [0, 360] }}
              transition={{ duration: 2, repeat: Infinity, ease: 'linear' }}
            >
              <Logo />
            </motion.div>

            {/* Progress bar */}
            <div className="w-48 h-[2px] bg-white/10 overflow-hidden rounded-full">
              <motion.div
                className="h-full bg-gradient-to-r from-[#FFD700] to-[#DAA520]"
                initial={{ width: '0%' }}
                animate={{ width: `${Math.min(progress, 100)}%` }}
                transition={{ ease: 'linear' }}
              />
            </div>

            {/* Counter */}
            <motion.span
              className="text-[#8899aa] text-sm font-mono"
              animate={{ opacity: [0.5, 1, 0.5] }}
              transition={{ duration: 1.5, repeat: Infinity }}
            >
              {Math.round(Math.min(progress, 100))}%
            </motion.span>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  )
}

// GSAP timeline loader with staggered content reveal after load
function gsapLoaderReveal() {
  const tl = gsap.timeline()
  tl.to('.loader-bar', { width: '100%', duration: 1.5, ease: 'power2.inOut' })
    .to('.loader-text', { y: -30, opacity: 0, duration: 0.4 }, '-=0.3')
    .to('.loader-screen', { yPercent: -100, duration: 0.8, ease: 'power4.inOut' })
    .from('.hero-title', { y: 60, opacity: 0, duration: 0.8, ease: 'power3.out' }, '-=0.3')
    .from('.hero-subtitle', { y: 40, opacity: 0, duration: 0.6 }, '-=0.5')
    .from('.hero-cta', { y: 30, opacity: 0, duration: 0.5 }, '-=0.3')
    .from('.nav-item', { y: -20, opacity: 0, stagger: 0.1, duration: 0.4 }, '-=0.4')
}
```

### Performance Considerations
- Loading animations should be lightweight CSS/Framer Motion — do NOT load Three.js during preloader
- Use `will-change: transform` for the loader exit animation
- Preload critical fonts and images during loader display time
- Loader exit animation should be under 800ms — users perceive >1s as slow
- Use `requestIdleCallback` for non-critical resource loading after main content renders
- Intersection Observer-based lazy loading for below-fold content

### Luxury/Premium Context Usage
- Cartier: Elegant watch-face inspired loading animation with rotating indices
- Lando Norris: Racing-themed progress bar with speedometer aesthetic
- Igloo Inc: Full 3D loading experience that introduces the site's visual language
- Premium rule: Loading should feel like the opening of a luxury product box — anticipation, then delight

---

## 6. TEXT ANIMATIONS

### Visual Effect
Text that animates character by character, word by word, or line by line. Split-text reveals, kinetic typography, variable font weight/width transitions, typewriter effects, scramble/decode text, scroll-linked text opacity changes, text gradient animations.

### Library/Dependency
```
motion (from "motion/react")                          # Animated text components
gsap + SplitText plugin (Club GreenSock)  # Professional text splitting
                                       # Note: SplitText is a paid plugin
                                       # Free alternative: split the text manually in React
```

### Exact Code Pattern

```jsx
// Character-by-character reveal (Framer Motion)
function AnimatedText({ text, delay = 0 }) {
  const variants = {
    hidden: {},
    visible: {
      transition: { staggerChildren: 0.03, delayChildren: delay }
    }
  }

  const charVariants = {
    hidden: { opacity: 0, y: 20 },
    visible: {
      opacity: 1,
      y: 0,
      transition: { duration: 0.4, ease: [0.25, 0.46, 0.45, 0.94] }
    }
  }

  return (
    <motion.span
      variants={variants}
      initial="hidden"
      animate="visible"
      aria-label={text}
      style={{ display: 'flex', flexWrap: 'wrap' }}
    >
      {text.split('').map((char, i) => (
        <motion.span key={i} variants={charVariants}>
          {char === ' ' ? '\u00A0' : char}
        </motion.span>
      ))}
    </motion.span>
  )
}

// Word-by-word scroll reveal
function ScrollTextReveal({ text }) {
  const ref = useRef(null)
  const { scrollYProgress } = useScroll({
    target: ref,
    offset: ['start 0.8', 'start 0.2']
  })

  const words = text.split(' ')
  return (
    <p ref={ref}>
      {words.map((word, i) => {
        const start = i / words.length
        const end = start + 1 / words.length
        return (
          <Word key={i} range={[start, end]} progress={scrollYProgress}>
            {word}
          </Word>
        )
      })}
    </p>
  )
}

function Word({ children, range, progress }) {
  const opacity = useTransform(progress, range, [0.2, 1])
  const color = useTransform(progress, range, ['#334155', '#FFFFFF'])
  return (
    <motion.span style={{ opacity, color }} className="inline-block mr-[0.25em]">
      {children}
    </motion.span>
  )
}

// GSAP text split and stagger (manual split — no paid plugin needed)
function gsapTextReveal(element) {
  // Split text into spans
  const text = element.textContent
  element.innerHTML = text.split('').map(char =>
    `<span class="char" style="display:inline-block">${char === ' ' ? '&nbsp;' : char}</span>`
  ).join('')

  gsap.from(element.querySelectorAll('.char'), {
    opacity: 0,
    y: 40,
    rotateX: -90,
    stagger: 0.02,
    duration: 0.6,
    ease: 'power3.out',
    scrollTrigger: {
      trigger: element,
      start: 'top 80%',
      once: true
    }
  })
}

// Glitch text effect (CSS-based)
const glitchCSS = `
.glitch-text {
  position: relative;
}
.glitch-text::before,
.glitch-text::after {
  content: attr(data-text);
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
}
.glitch-text::before {
  color: #ff6b6b;
  animation: glitch-1 3s infinite linear alternate-reverse;
  clip-path: polygon(0 0, 100% 0, 100% 45%, 0 45%);
}
.glitch-text::after {
  color: #4ecdc4;
  animation: glitch-2 2s infinite linear alternate-reverse;
  clip-path: polygon(0 55%, 100% 55%, 100% 100%, 0 100%);
}
@keyframes glitch-1 {
  0%, 100% { transform: translate(0); }
  20% { transform: translate(-2px, 2px); }
  40% { transform: translate(-2px, -2px); }
  60% { transform: translate(2px, 2px); }
  80% { transform: translate(2px, -2px); }
}
`

// Scramble/decode text effect
function useScrambleText(text, isActive, speed = 50) {
  const [displayed, setDisplayed] = useState('')
  const chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'

  useEffect(() => {
    if (!isActive) { setDisplayed(''); return }
    let iteration = 0
    const interval = setInterval(() => {
      setDisplayed(text.split('').map((char, i) => {
        if (i < iteration) return text[i]
        return chars[Math.floor(Math.random() * chars.length)]
      }).join(''))
      if (iteration >= text.length) clearInterval(interval)
      iteration += 1 / 3
    }, speed)
    return () => clearInterval(interval)
  }, [text, isActive])
  return displayed
}
```

### Performance Considerations
- Character-by-character animations create many DOM elements — limit to titles/hero text only
- Use `will-change: transform, opacity` on text containers during animation, remove after
- `staggerChildren: 0.02-0.03` is the sweet spot for readable character reveals
- For body text, use word-level or line-level splits instead of character-level
- CSS `clip-path` for glitch effects is GPU-accelerated
- Avoid re-rendering scramble text on every frame — use `requestAnimationFrame` or intervals

### Luxury/Premium Context Usage
- The Renaissance Edition: Bold serif kinetic typography with scroll-linked reveals
- David Whyte Experience: Poetry-as-art with atmospheric text animations
- Terminal Industries: Industrial monospace text with decode/scramble effects
- Premium rule: Text animations in luxury contexts are slower, more deliberate. Stagger 0.04s per character, not 0.02s. Breathing room between words.

---

## 7. PARTICLE SYSTEMS

### Visual Effect
Floating ambient particles, interactive particle fields that respond to cursor, explosion effects, connected-node networks, star fields, snow/rain, sparkles. Creates atmosphere and depth. Gold/white particles on dark backgrounds are the luxury standard.

### Library/Dependency
```
three / @react-three/fiber       # Primary: high-performance particle systems
@react-three/drei                # Sparkles, Stars, Cloud helpers
tsparticles / @tsparticles/react # 2D canvas particle system
                                 # (lighter weight, no WebGL needed)
```

### Exact Code Pattern — Three.js/R3F Particles

```jsx
import { Canvas, useFrame } from '@react-three/fiber'
import { Sparkles, Stars } from '@react-three/drei'
import * as THREE from 'three'

// Drei Sparkles — easiest premium particles
function AmbientParticles() {
  return (
    <>
      <Sparkles
        count={40}
        scale={10}
        size={3}
        speed={0.3}
        color="#FFD700"
        opacity={0.6}
      />
      <Sparkles
        count={20}
        scale={15}
        size={1.5}
        speed={0.15}
        color="#FFFFFF"
        opacity={0.3}
      />
    </>
  )
}

// Custom instanced particle system (higher performance for many particles)
function ParticleField({ count = 200 }) {
  const mesh = useRef()
  const dummy = useMemo(() => new THREE.Object3D(), [])

  const particles = useMemo(() => {
    const temp = []
    for (let i = 0; i < count; i++) {
      const x = (Math.random() - 0.5) * 20
      const y = (Math.random() - 0.5) * 20
      const z = (Math.random() - 0.5) * 10
      const scale = Math.random() * 0.5 + 0.1
      const speed = Math.random() * 0.5 + 0.1
      temp.push({ x, y, z, scale, speed })
    }
    return temp
  }, [count])

  useFrame((state) => {
    particles.forEach((particle, i) => {
      const { x, y, z, scale, speed } = particle
      const t = state.clock.elapsedTime
      dummy.position.set(
        x + Math.sin(t * speed + i) * 0.5,
        y + Math.cos(t * speed + i * 0.5) * 0.3,
        z + Math.sin(t * speed * 0.5) * 0.2
      )
      dummy.scale.setScalar(scale * (1 + Math.sin(t * speed) * 0.2))
      dummy.updateMatrix()
      mesh.current.setMatrixAt(i, dummy.matrix)
    })
    mesh.current.instanceMatrix.needsUpdate = true
  })

  return (
    <instancedMesh ref={mesh} args={[null, null, count]}>
      <sphereGeometry args={[1, 8, 8]} />
      <meshBasicMaterial color="#FFD700" transparent opacity={0.6} />
    </instancedMesh>
  )
}
```

### Exact Code Pattern — GLSL Noise-Based Particles (Shader)

```glsl
// GLSL vertex/fragment shader for point-based particles
// Vertex shader
uniform float uTime;
uniform float uSize;
attribute float aScale;
attribute float aSpeed;

void main() {
  vec3 pos = position;
  float t = uTime * aSpeed;

  // Organic floating motion using sin/cos
  pos.x += sin(t + position.y * 2.0) * 0.3;
  pos.y += cos(t * 0.7 + position.x * 1.5) * 0.2;
  pos.z += sin(t * 0.5 + position.z) * 0.15;

  vec4 mvPosition = modelViewMatrix * vec4(pos, 1.0);
  gl_PointSize = uSize * aScale * (300.0 / -mvPosition.z);
  gl_Position = projectionMatrix * mvPosition;
}

// Fragment shader — soft circle particle
void main() {
  float dist = length(gl_PointCoord - vec2(0.5));
  if (dist > 0.5) discard;
  float alpha = smoothstep(0.5, 0.1, dist);
  gl_FragColor = vec4(1.0, 0.843, 0.0, alpha * 0.6); // #FFD700 gold
}
```

### Exact Code Pattern — 2D Canvas Particles (Lighter Weight)

```jsx
import { useCallback, useEffect, useRef } from 'react'

function CanvasParticles({ count = 30, color = '#FFD700' }) {
  const canvasRef = useRef(null)
  const particlesRef = useRef([])
  const mouseRef = useRef({ x: 0, y: 0 })

  useEffect(() => {
    const canvas = canvasRef.current
    const ctx = canvas.getContext('2d')
    let animationId

    // Initialize particles
    particlesRef.current = Array.from({ length: count }, () => ({
      x: Math.random() * canvas.width,
      y: Math.random() * canvas.height,
      size: Math.random() * 2 + 0.5,
      speedX: (Math.random() - 0.5) * 0.5,
      speedY: (Math.random() - 0.5) * 0.5,
      opacity: Math.random() * 0.5 + 0.1
    }))

    const animate = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height)

      particlesRef.current.forEach(p => {
        p.x += p.speedX
        p.y += p.speedY

        // Wrap around edges
        if (p.x < 0) p.x = canvas.width
        if (p.x > canvas.width) p.x = 0
        if (p.y < 0) p.y = canvas.height
        if (p.y > canvas.height) p.y = 0

        // Draw particle with glow
        ctx.beginPath()
        ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2)
        ctx.fillStyle = color
        ctx.globalAlpha = p.opacity
        ctx.shadowBlur = 15
        ctx.shadowColor = color
        ctx.fill()
      })

      ctx.globalAlpha = 1
      ctx.shadowBlur = 0
      animationId = requestAnimationFrame(animate)
    }

    animate()
    return () => cancelAnimationFrame(animationId)
  }, [count, color])

  return (
    <canvas
      ref={canvasRef}
      className="fixed inset-0 pointer-events-none z-0"
      width={window.innerWidth}
      height={window.innerHeight}
    />
  )
}
```

### Performance Considerations
- Use `instancedMesh` for >100 particles (single draw call vs hundreds)
- Drei `Sparkles` uses instancing internally — good for up to ~100 particles
- 2D Canvas is lighter than WebGL for <50 particles — no GPU context needed
- Always use `gl.POINTS` with point sprites for shader-based particles (not individual meshes)
- Limit particle count on mobile: 20-30 max for 2D, 50-100 for 3D
- Use `AdaptiveDpr` and `PerformanceMonitor` to auto-reduce on weak devices
- Particle size should decrease with distance (`gl_PointSize *= 1.0 / -mvPosition.z`)

### Luxury/Premium Context Usage
- Lando Norris: Ambient racing-spark particles in gold/orange
- Cartier: Subtle diamond-like sparkle particles on dark backgrounds
- Igloo Inc: Interactive particle networks that respond to cursor
- Premium rule: Fewer, larger, slower particles. Gold/warm white on dark. Avoid neon/rainbow.

---

## 8. CURSOR EFFECTS

### Visual Effect
Custom cursors that replace the default pointer. Magnetic attraction to interactive elements, cursor trails with particles or glow, reveal masks that follow the cursor, cursor-powered distortion effects, custom scrollbars. Creates a sense of direct manipulation and craft.

### Library/Dependency
```
framer-motion (useMotionValue, useSpring)  # Primary: smooth cursor tracking
gsap (quickTo)                             # Alternative: performant cursor following
vanilla JS                                 # For custom scrollbar (CSS + JS hybrid)
```

### Exact Code Pattern

```jsx
// Premium custom cursor with magnetic effect
function CustomCursor() {
  const cursorRef = useRef(null)
  const cursorX = useMotionValue(-100)
  const cursorY = useMotionValue(-100)
  const springX = useSpring(cursorX, { stiffness: 500, damping: 28 })
  const springY = useSpring(cursorY, { stiffness: 500, damping: 28 })
  const [isHovering, setIsHovering] = useState(false)
  const [cursorText, setCursorText] = useState('')

  useEffect(() => {
    const moveCursor = (e) => {
      cursorX.set(e.clientX)
      cursorY.set(e.clientY)
    }
    window.addEventListener('mousemove', moveCursor)
    return () => window.removeEventListener('mousemove', moveCursor)
  }, [])

  return (
    <>
      {/* Hide default cursor globally: body { cursor: none } */}
      <motion.div
        ref={cursorRef}
        className="fixed top-0 left-0 pointer-events-none z-[9999] mix-blend-difference"
        style={{ x: springX, y: springY }}
      >
        <motion.div
          animate={{
            width: isHovering ? 60 : 16,
            height: isHovering ? 60 : 16,
            x: isHovering ? -22 : 0,
            y: isHovering ? -22 : 0
          }}
          transition={{ type: 'spring', stiffness: 300, damping: 20 }}
          className="rounded-full bg-white flex items-center justify-center text-black text-xs"
        >
          {cursorText}
        </motion.div>
      </motion.div>
    </>
  )
}

// Cursor trail effect
function CursorTrail() {
  const [trail, setTrail] = useState([])
  const MAX_TRAIL = 15

  useEffect(() => {
    const handleMove = (e) => {
      setTrail(prev => {
        const newTrail = [...prev, { x: e.clientX, y: e.clientY, id: Date.now() }]
        return newTrail.slice(-MAX_TRAIL)
      })
    }
    window.addEventListener('mousemove', handleMove)
    return () => window.removeEventListener('mousemove', handleMove)
  }, [])

  return (
    <div className="fixed inset-0 pointer-events-none z-[9998]">
      <AnimatePresence>
        {trail.map((point, i) => (
          <motion.div
            key={point.id}
            initial={{ opacity: 0.6, scale: 1 }}
            animate={{ opacity: 0, scale: 0 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.8 }}
            className="absolute w-2 h-2 rounded-full bg-[#FFD700]"
            style={{
              left: point.x - 4,
              top: point.y - 4,
              opacity: (i / MAX_TRAIL) * 0.5
            }}
          />
        ))}
      </AnimatePresence>
    </div>
  )
}

// GSAP quickTo — most performant cursor following
function gsapCursor() {
  const xSetter = gsap.quickTo('.custom-cursor', 'x', {
    duration: 0.3, ease: 'power3.out'
  })
  const ySetter = gsap.quickTo('.custom-cursor', 'y', {
    duration: 0.3, ease: 'power3.out'
  })

  window.addEventListener('mousemove', (e) => {
    xSetter(e.clientX)
    ySetter(e.clientY)
  })
}

// Custom scrollbar (CSS + JS)
const customScrollbarCSS = `
/* Custom scrollbar — works in Chromium/Safari */
::-webkit-scrollbar {
  width: 6px;
}
::-webkit-scrollbar-track {
  background: #010610;
}
::-webkit-scrollbar-thumb {
  background: linear-gradient(to bottom, #FFD700, #DAA520);
  border-radius: 3px;
}
::-webkit-scrollbar-thumb:hover {
  background: linear-gradient(to bottom, #FFFACD, #FFD700);
}

/* Firefox */
html {
  scrollbar-width: thin;
  scrollbar-color: #FFD700 #010610;
}
`

// Scroll progress indicator (alternative to custom scrollbar)
function ScrollProgressIndicator() {
  const { scrollYProgress } = useScroll()
  const scaleY = useSpring(scrollYProgress, { stiffness: 100, damping: 30 })

  return (
    <motion.div
      className="fixed top-0 left-0 right-0 h-[2px] bg-gradient-to-r from-[#FFD700] to-[#DAA520] origin-top z-50"
      style={{ scaleY }}
    />
  )
}
```

### Performance Considerations
- `gsap.quickTo()` is the most performant way to follow cursor — avoids React re-renders entirely
- Framer Motion `useMotionValue` + `useSpring` avoids re-renders too (operates outside React)
- Limit trail particles to 10-15 max
- Use `mix-blend-difference` for cursor to ensure visibility on all backgrounds
- Custom cursor should have `pointer-events: none` to prevent interference
- Use CSS scrollbar styling (not JS) when possible — zero performance cost
- On mobile, disable custom cursor entirely — show default touch behavior

### Luxury/Premium Context Usage
- Igloo Inc: Custom cursor that interacts with 3D scene elements
- Ponpon Mania: Playful cursor that changes shape on different sections
- Terminal Industries: Cursor-triggered WebGL distortion effects
- Premium rule: Cursor effects should feel invisible until noticed. Subtle magnetic pull on buttons, gentle glow trail. Never jarring.

---

## 9. HOVER EFFECTS

### Visual Effect
Rich hover states that go beyond simple color changes. Card lift with perspective tilt, image zoom/reveal on hover, border glow animations, content sliding/revealing, 3D card rotation, magnetic attraction, tooltip animations, gallery image expansion.

### Library/Dependency
```
framer-motion (whileHover, useMotionValue, useTransform)  # Primary
vanilla-tilt.js / react-tilt                               # 3D perspective tilt
css @property                                              # Animated gradients on borders
```

### Exact Code Pattern

```jsx
// 3D perspective card tilt (vanilla implementation)
function TiltCard({ children, className }) {
  const ref = useRef(null)
  const x = useMotionValue(0)
  const y = useMotionValue(0)

  const rotateX = useTransform(y, [-0.5, 0.5], [8, -8])
  const rotateY = useTransform(x, [-0.5, 0.5], [-8, 8])

  const handleMouse = (e) => {
    const rect = ref.current.getBoundingClientRect()
    const px = (e.clientX - rect.left) / rect.width - 0.5
    const py = (e.clientY - rect.top) / rect.height - 0.5
    x.set(px)
    y.set(py)
  }

  const handleLeave = () => { x.set(0); y.set(0) }

  return (
    <motion.div
      ref={ref}
      onMouseMove={handleMouse}
      onMouseLeave={handleLeave}
      style={{ rotateX, rotateY, transformStyle: 'preserve-3d' }}
      whileHover={{ scale: 1.02, transition: { duration: 0.3 } }}
      className={className}
    >
      {children}
    </motion.div>
  )
}

// Image reveal on hover (mask sliding)
<motion.div className="relative overflow-hidden rounded-lg">
  <motion.img
    src={image}
    whileHover={{ scale: 1.1 }}
    transition={{ duration: 0.6, ease: [0.25, 0.46, 0.45, 0.94] }}
  />
  <motion.div
    className="absolute inset-0 bg-gradient-to-t from-[#010610] via-transparent to-transparent"
    initial={{ opacity: 0 }}
    whileHover={{ opacity: 1 }}
    transition={{ duration: 0.3 }}
  >
    <motion.div
      initial={{ y: 20, opacity: 0 }}
      whileHover={{ y: 0, opacity: 1 }}
      transition={{ delay: 0.1, duration: 0.3 }}
      className="absolute bottom-0 p-6 text-white"
    >
      <h3>{title}</h3>
      <p>{description}</p>
    </motion.div>
  </motion.div>
</motion.div>

// Animated gradient border on hover (CSS @property)
const gradientBorderCSS = `
@property --angle {
  syntax: '<angle>';
  initial-value: 0deg;
  inherits: false;
}

.gradient-border-card {
  position: relative;
  border-radius: 16px;
  overflow: hidden;
}

.gradient-border-card::before {
  content: '';
  position: absolute;
  inset: 0;
  border-radius: 16px;
  padding: 1px;
  background: linear-gradient(
    var(--angle),
    #FFD700, #DAA520, transparent, #FFD700
  );
  -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
  -webkit-mask-composite: xor;
  mask-composite: exclude;
  opacity: 0;
  transition: opacity 0.3s;
}

.gradient-border-card:hover::before {
  opacity: 1;
  animation: rotate-gradient 3s linear infinite;
}

@keyframes rotate-gradient {
  to { --angle: 360deg; }
}
`

// Sweep/shimmer button hover (premium CTA)
<motion.button
  className="relative overflow-hidden px-8 py-3 bg-gradient-to-r from-[#FFD700] to-[#DAA520] text-[#010610] font-semibold rounded-lg"
  whileHover={{ scale: 1.02 }}
  whileTap={{ scale: 0.98 }}
>
  {/* Shimmer sweep effect */}
  <motion.div
    className="absolute inset-0 -translate-x-full bg-gradient-to-r from-transparent via-white/30 to-transparent"
    animate={{ x: ['-100%', '100%'] }}
    transition={{ duration: 2, repeat: Infinity, repeatDelay: 3 }}
  />
  <span className="relative z-10">Explore Collection</span>
</motion.button>

// Glassmorphism card with hover glow
<motion.div
  className="backdrop-blur-xl bg-white/5 border border-[#FFD700]/20 rounded-2xl p-6"
  whileHover={{
    borderColor: 'rgba(255, 215, 0, 0.4)',
    boxShadow: '0 0 40px rgba(255, 215, 0, 0.15)',
    transition: { duration: 0.3 }
  }}
>
  <CardContent />
</motion.div>
```

### Performance Considerations
- 3D tilt uses `transformStyle: 'preserve-3d'` — only apply to cards actually in viewport
- Image scale on hover: use `will-change: transform` on the image container
- CSS `@property` animated gradients are GPU-accelerated in Chromium browsers
- Limit shimmer/sweep animations to visible elements (use IntersectionObserver)
- Glassmorphism `backdrop-blur` is expensive — limit to 2-3 visible cards at once
- `perspective` on parent enables 3D transforms (800-1000px is comfortable)

### Luxury/Premium Context Usage
- Cartier: Subtle gold border glow on hover, images zoom slightly with easing
- Dropbox Brand: Bold color transitions on hover with spring physics
- Premium rule: Hover should feel like touching a physical luxury object — slight weight, responsive, satisfying. Never flashy or distracting.

---

## 10. LAYOUT ANIMATIONS

### Visual Effect
Elements rearrange, resize, and reposition with smooth animation. Filter/sort transitions in grids, accordion expand/collapse, tab switching with shared elements, modal open/close with layout shift, bento grid reorganization, sidebar toggle with content reflow.

### Library/Dependency
```
framer-motion (layout, layoutId, LayoutGroup)  # Primary: automatic FLIP animations
framer-motion (Reorder)                         # Drag-to-reorder lists
@react-spring/web                               # Alternative: spring-physics layout
```

### Exact Code Pattern

```jsx
import { motion, LayoutGroup, AnimatePresence, Reorder } from 'framer-motion'

// Automatic layout animation (FLIP-based)
<motion.div layout>
  {/* Any change to size, position, or order animates automatically */}
  <Content />
</motion.div>

// Shared element transitions between layouts
<LayoutGroup>
  {items.map(item => (
    <motion.div key={item.id} layout>
      {item.isSelected && (
        <motion.div layoutId="selected-bg" className="bg-[#FFD700]/20 rounded-lg" />
      )}
      <span>{item.name}</span>
    </motion.div>
  ))}
</LayoutGroup>

// Filter/sort animation for grid
function AnimatedGrid({ items, filter }) {
  const filtered = items.filter(item =>
    filter === 'all' || item.category === filter
  )

  return (
    <LayoutGroup>
      <motion.div layout className="grid grid-cols-3 gap-6">
        <AnimatePresence>
          {filtered.map(item => (
            <motion.div
              key={item.id}
              layout
              initial={{ opacity: 0, scale: 0.8 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.8 }}
              transition={{ duration: 0.4, ease: [0.25, 0.46, 0.45, 0.94] }}
            >
              <Card item={item} />
            </motion.div>
          ))}
        </AnimatePresence>
      </motion.div>
    </LayoutGroup>
  )
}

// Accordion with layout animation
function Accordion({ title, children, isOpen }) {
  return (
    <motion.div layout className="border-b border-white/10">
      <motion.button
        layout
        className="w-full flex justify-between items-center py-4"
        onClick={() => setIsOpen(!isOpen)}
      >
        <span>{title}</span>
        <motion.span
          animate={{ rotate: isOpen ? 180 : 0 }}
          transition={{ duration: 0.3 }}
        >
          <ChevronDown />
        </motion.span>
      </motion.button>
      <AnimatePresence>
        {isOpen && (
          <motion.div
            layout
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            transition={{ duration: 0.3, ease: [0.25, 0.46, 0.45, 0.94] }}
          >
            {children}
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  )
}

// Modal with layout shift (content reflows around modal)
function ModalWithLayout({ isOpen, children }) {
  return (
    <>
      <AnimatePresence>
        {isOpen && (
          <>
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="fixed inset-0 bg-black/60 backdrop-blur-sm z-40"
            />
            <motion.div
              layout
              initial={{ opacity: 0, scale: 0.9, y: 20 }}
              animate={{ opacity: 1, scale: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.95, y: 10 }}
              transition={{ type: 'spring', stiffness: 300, damping: 25 }}
              className="fixed inset-4 md:inset-auto md:top-1/2 md:left-1/2 md:-translate-x-1/2 md:-translate-y-1/2 md:w-[600px] md:max-h-[80vh] bg-[#0a1628] border border-[#FFD700]/20 rounded-2xl overflow-auto z-50"
            >
              {children}
            </motion.div>
          </>
        )}
      </AnimatePresence>
    </>
  )
}

// Reorderable list (drag to reorder)
function ReorderableList({ items, onReorder }) {
  return (
    <Reorder.Group axis="y" values={items} onReorder={onReorder}>
      {items.map(item => (
        <Reorder.Item
          key={item.id}
          value={item}
          className="flex items-center gap-4 p-4 bg-white/5 rounded-lg mb-2 cursor-grab active:cursor-grabbing"
          whileDrag={{ scale: 1.05, boxShadow: '0 10px 30px rgba(0,0,0,0.3)' }}
        >
          <DragHandle />
          <span>{item.name}</span>
        </Reorder.Item>
      ))}
    </Reorder.Group>
  )
}

// Bento grid with layout animation
function BentoGrid() {
  const [expanded, setExpanded] = useState(null)

  return (
    <LayoutGroup>
      <motion.div layout className="grid grid-cols-4 gap-4">
        {tiles.map(tile => (
          <motion.div
            key={tile.id}
            layout
            onClick={() => setExpanded(expanded === tile.id ? null : tile.id)}
            className={cn(
              'rounded-2xl overflow-hidden cursor-pointer',
              expanded === tile.id ? 'col-span-2 row-span-2' : 'col-span-1 row-span-1'
            )}
            transition={{ duration: 0.5, ease: [0.25, 0.46, 0.45, 0.94] }}
          >
            <TileContent tile={tile} />
          </motion.div>
        ))}
      </motion.div>
    </LayoutGroup>
  )
}
```

### Performance Considerations
- `layout` prop triggers FLIP calculations — use sparingly on elements that change position
- Wrap multiple `layout` elements in `<LayoutGroup>` for coordinated animations
- `layoutId` creates shared element transitions — use for elements that "move" between containers
- Animate `height: 'auto'` is supported by Framer Motion but triggers reflows — limit usage
- For large grids (20+ items), use CSS transitions instead of layout animations
- `Reorder` uses drag gestures — limit to lists under 20 items for smooth dragging
- Bento grid expansion: ensure `grid-template-columns` uses fixed values, not `auto`

### Luxury/Premium Context Usage
- Dropbox Brand: Bento grid layout with animated category filters and card expansion
- Streamline: Parametric layout variations with smooth reflow animations
- Premium rule: Layout changes should feel like architectural movement — weighted, purposeful, with spring physics. Never snappy or mechanical.

---

## CROSS-CUTTING: GSAP EASING REFERENCE

Default ease: `"power1.out"`. Override globally: `gsap.defaults({ ease: 'power2.in', duration: 1 })`

| Ease | Feel | Usage |
|------|------|-------|
| `power1` | Gentle, subtle | Background animations, opacity |
| `power2` | Medium weight | Most UI transitions |
| `power3` | Heavy, dramatic | Hero reveals, page transitions |
| `power4` | Maximum weight | Premium entrances |
| `back.out(1.7)` | Slight overshoot | Button animations, cards |
| `expo.out` | Fast start, slow end | Scroll-triggered reveals |
| `circ.out` | Smooth arc | Parallax elements |
| `elastic.out(1, 0.3)` | Bouncy | Playful micro-interactions |
| `steps(10)` | Stepped/digital | Counter animations |
| `CustomEase.create()` | Custom cubic bezier | Brand-specific motion |

## CROSS-CUTTING: AWWWARDS TECHNOLOGY STACK (2024-2026)

Based on analysis of all Awwwards SOTY/SOTM winners 2024-2026:

| Technology | Presence in Winners |
|-----------|---------------------|
| GSAP + ScrollTrigger | ~85% |
| Three.js / WebGL | ~40% |
| Next.js | ~50% |
| React | ~70% |
| Locomotive Scroll / Lenis | ~25% |
| Anime.js | ~15% |
| Framer Motion | Growing, ~20% |
| React Three Fiber | Growing, ~15% |

### Top Typefaces in Award Winners
GT family, ABC (Diatype/Sans), Aeonik, Founders Grotesk, Canela, Druk, Circular, Domaine, Epilogue, Fragment Mono

### Premium Color Systems
- Dark luxury: #000000-#111111 + gold/warm accent
- High contrast: Pure black + white, minimal mid-tones
- Gradient mesh: Multi-color WebGL-driven gradients
- Earth tones: Browns, terracotta, sage (architecture/lifestyle)
- Neon accent: Electric blue/purple/green on ultra-dark (tech/gaming)

## CROSS-CUTTING: PERFORMANCE RULES

1. Animate only: `transform`, `opacity`, `clipPath`, `filter` (GPU-accelerated)
2. Never animate: `width`, `height`, `top`, `left`, `margin`, `padding`
3. Limit concurrent animations to ~12 on mobile
4. Use `will-change` sparingly, let Framer Motion manage it
5. Lazy-load Three.js/3D components below the fold
6. `requestAnimationFrame` > `setInterval` for any JS animation
7. Debounce resize/scroll handlers that recalculate positions
8. Use `IntersectionObserver` to trigger animations only for visible elements
9. Target 60fps on desktop, 30fps acceptable on mobile for complex 3D
10. Profile with Chrome DevTools Performance tab — eliminate layout thrashing

---
name: AILEX Framework — Accessibility (a11y)
description: Padrões completos de acessibilidade WCAG 2.2/3.0, testing, keyboard nav, screen readers — permanente
type: reference
originSessionId: 47f77096-86cd-4bdc-821e-17a420ab5a0c
---
# AILEX FRAMEWORK — ACCESSIBILITY (a11y) v1.0

Pesquisa: Maio 2026 | Permanente

---

## 1. WCAG 2.2 — Novos Critérios (2025)

### Novos AA (obrigatório)
| Critério | Nome | Aplicação AILEX |
|----------|------|-----------------|
| 2.4.11 | Focus Not Obscured (Minimum) | Focus nunca escondido por sticky headers/footers |
| 2.4.12 | Focus Not Obscured (Enhanced) | Focus completamente visível |
| 2.4.13 | Focus Appearance | Focus indicator ≥ 2px, contrast ≥ 3:1 |
| 2.5.7 | Dragging Movements | Alternativa a drag sem ser dragging |
| 2.5.8 | Target Size (Minimum) | Touch targets ≥ 24x24px AA (44x44 recomendado) |
| 3.2.6 | Consistent Help | Help mechanism na mesma localização |
| 3.3.7 | Redundant Entry | Não pedir mesma informação 2x |
| 3.3.8 | Accessible Authentication | Cognitive function test não obrigatório |
| 3.3.9 | Accessible Authentication (Enhanced) | Password managers suportados |

### WCAG 3.0 Draft — Preparar
- Testes baseados em funcionalidade, não técnica
- Novos scoring methods (0-4 scale)
- More inclusive cognitive disability criteria
- **Não adoptar ainda** — monitorizar evolução

---

## 2. Focus Management — Padrões AILEX

### Focus Indicator (Obrigatório em todos os projectos)
```css
/* Focus ring premium — gold accent */
*:focus-visible {
  outline: 2px solid #C9A84C;
  outline-offset: 2px;
  border-radius: 4px;
}

/* Nunca remover focus — usar :focus-visible */
/* NÃO usar: *:focus { outline: none; } */

/* Skip navigation link */
.skip-nav {
  position: absolute;
  top: -100%;
  left: 0;
  z-index: 10000;
  padding: 1rem 2rem;
  background: #010610;
  color: #C9A84C;
  border: 2px solid #C9A84C;
  font-weight: 600;
}
.skip-nav:focus {
  top: 0;
}
```

### Skip Navigation
```tsx
function SkipNav() {
  return (
    <a href="#main-content" className="skip-nav">
      Skip to main content
    </a>
  );
}
```

### Focus Trap (Modals/Dialogs)
```tsx
import { FocusTrap } from '@headlessui/react';

// Headless UI Dialog já tem focus trap built-in
<Dialog onClose={close}>
  <DialogPanel>
    <DialogTitle>Title</DialogTitle>
    <DialogDescription>Description</DialogDescription>
    {/* Focus fica preso dentro do dialog */}
  </DialogPanel>
</Dialog>
```

### Focus Restoration (Modal close)
```tsx
// Guardar o elemento que abriu o modal
const triggerRef = useRef<HTMLButtonElement>(null);

<button ref={triggerRef} onClick={openModal}>Open</button>

// Ao fechar, restaurar focus
const closeModal = () => {
  setIsOpen(false);
  // Restaurar focus ao trigger
  requestAnimationFrame(() => triggerRef.current?.focus());
};
```

---

## 3. Keyboard Navigation Patterns

### Arrow Key Navigation (Tabs, Menus)
```tsx
function useArrowNavigation(items: HTMLElement[]) {
  const [activeIndex, setActiveIndex] = useState(0);

  const handleKeyDown = (e: React.KeyboardEvent) => {
    switch (e.key) {
      case 'ArrowDown':
      case 'ArrowRight':
        e.preventDefault();
        setActiveIndex((prev) => (prev + 1) % items.length);
        break;
      case 'ArrowUp':
      case 'ArrowLeft':
        e.preventDefault();
        setActiveIndex((prev) => (prev - 1 + items.length) % items.length);
        break;
      case 'Home':
        e.preventDefault();
        setActiveIndex(0);
        break;
      case 'End':
        e.preventDefault();
        setActiveIndex(items.length - 1);
        break;
    }
  };

  useEffect(() => {
    items[activeIndex]?.focus();
  }, [activeIndex, items]);

  return { activeIndex, handleKeyDown };
}
```

### Keyboard Shortcuts (Cmd+K palette)
```tsx
useEffect(() => {
  const handler = (e: KeyboardEvent) => {
    if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
      e.preventDefault();
      setOpenPalette(true);
    }
    if (e.key === 'Escape') {
      setOpenPalette(false);
    }
  };
  window.addEventListener('keydown', handler);
  return () => window.removeEventListener('keydown', handler);
}, []);
```

---

## 4. ARIA Patterns — React

### Landmark Roles
```tsx
<header role="banner">
<nav role="navigation" aria-label="Main navigation">
<main id="main-content" role="main">
<footer role="contentinfo">
<aside role="complementary" aria-label="Sidebar">
```

### Live Regions (Toast/Notifications)
```tsx
// Para toasts dinâmicos
<div role="status" aria-live="polite" aria-atomic="true" className="sr-only">
  {toastMessage}
</div>

// Para alertas urgentes
<div role="alert" aria-live="assertive">
  {errorMessage}
</div>

// Screen reader only text
.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border: 0;
}
```

### Image Alt Text Patterns
```tsx
// Decorativo — sem alt
<img src="/ornament.svg" alt="" role="presentation" />

// Informativo — alt descritivo
<img src="/hero.jpg" alt="Entrance of the Israeli Foundation headquarters" />

// Accionável — descreve acção
<button aria-label="Open navigation menu"><MenuIcon /></button>

// Complexo (gráficos) — long description
<figure>
  <img src="/chart.jpg" alt="Membership growth chart" />
  <figcaption>Detailed description...</figcaption>
</figure>
```

---

## 5. Reduced Motion Support

### CSS Media Query
```css
/* Respeitar preferência do usuário */
@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```

### React Hook
```tsx
function useReducedMotion(): boolean {
  const [reduced, setReduced] = useState(false);

  useEffect(() => {
    const mq = window.matchMedia('(prefers-reduced-motion: reduce)');
    setReduced(mq.matches);
    const handler = (e: MediaQueryListEvent) => setReduced(e.matches);
    mq.addEventListener('change', handler);
    return () => mq.removeEventListener('change', handler);
  }, []);

  return reduced;
}

// Uso com Framer Motion
const reduced = useReducedMotion();
<motion.div
  initial={reduced ? { opacity: 1 } : { opacity: 0, y: 40 }}
  animate={{ opacity: 1, y: 0 }}
  transition={reduced ? { duration: 0 } : { duration: 0.7 }}
/>
```

---

## 6. Color Contrast Standards

### WCAG AA Contrast Ratios
| Elemento | Ratio Mínimo |
|----------|-------------|
| Normal text (< 18px) | 4.5:1 |
| Large text (≥ 18px bold / 24px) | 3:1 |
| UI components / graphical objects | 3:1 |

### Paleta AILEX — Verificação
```yaml
# Em fundo #010610 (bg principal)
gold_text: #C9A84C on #010610 → contrast ~8:1 ✅
white_text: #FFFFFF on #010610 → contrast ~19:1 ✅
muted_text: #8899aa on #010610 → contrast ~5:1 ✅
gold_btn: #C9A84C on dark → ✅

# Cuidado com:
gold_on_gold_bg: #C9A84C on glass bg → pode falhar
muted_on_surface: #6b7280 on #0a1628 → verificar (~3.5:1) ⚠️
```

---

## 7. Testing Tools

### axe-core (Automated)
```bash
npm install -D @axe-core/react
```
```tsx
// Development only
if (process.env.NODE_ENV === 'development') {
  const axe = require('@axe-core/react');
  axe(React, ReactDOM, 1000);
}
```

### Lighthouse Accessibility Audit
```bash
# CLI
npx lighthouse https://site.com --only-categories=accessibility --output=json

# Target: score ≥ 90
```

### Pa11y (CI/CD)
```bash
npm install -g pa11y
pa11y https://site.com --standard WCAG2AA
```

### Manual Testing Checklist
```
- [ ] Tab through entire page — tudo acessível?
- [ ] Screen reader (VoiceOver/NVDA) — conteúdo faz sentido?
- [ ] Zoom a 200% — layout mantém-se?
- [ ] High contrast mode — visível?
- [ ] Reduced motion — animações param?
- [ ] Touch targets ≥ 44px em mobile
- [ ] Form labels associados correctamente
- [ ] Error messages acessíveis (aria-describedby)
```

---

## 8. Semantic HTML — Checklist AILEX

```tsx
// ✅ CORRECTO
<header>
  <nav aria-label="Main">
    <ul><li><a href="/">Home</a></li></ul>
  </nav>
</header>
<main id="main-content">
  <section aria-labelledby="hero-title">
    <h1 id="hero-title">Title</h1>
  </section>
  <article>
    <h2>Subtitle</h2>
    <p>Content</p>
    <figure>
      <img src="/img.jpg" alt="Description" />
      <figcaption>Caption</figcaption>
    </figure>
  </article>
</main>
<footer>
  <nav aria-label="Footer">
    <ul><li><a href="/privacy">Privacy</a></li></ul>
  </nav>
</footer>

// ❌ EVITAR
<div class="header">
  <div class="nav">
    <div class="link">Home</div>
  </div>
</div>
```

---

*Fontes: WCAG 2.2 (W3C 2023), WCAG 3.0 Draft (W3C 2025), axe-core, Pa11y, Lighthouse, ARIA Authoring Practices Guide, Inclusive Components — Pesquisa Maio 2026*

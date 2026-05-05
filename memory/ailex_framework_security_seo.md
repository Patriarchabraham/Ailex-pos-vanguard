---
name: AILEX Framework — Security & SEO/Performance
description: Padrões de segurança web, SEO técnico, performance optimization, Core Web Vitals — permanente
type: reference
originSessionId: 47f77096-86cd-4bdc-821e-17a420ab5a0c
---
# AILEX FRAMEWORK — SECURITY & SEO/PERFORMANCE v1.0

Pesquisa: Maio 2026 | Permanente

---

# PARTE I — SEGURANÇA

## 1. OWASP Top 10 (2025) — React/Vite Checklist

| # | Risco | Prevenção no AILEX |
|---|-------|--------------------|
| A01 | Broken Access Control | Auth middleware, role-based routes |
| A02 | Cryptographic Failures | HTTPS only, no sensitive data in localStorage |
| A03 | Injection | React JSX auto-escapes, parameterized queries |
| A04 | Insecure Design | Input validation com Zod, rate limiting |
| A05 | Security Misconfiguration | CSP headers, env vars, no debug in prod |
| A06 | Vulnerable Components | npm audit, Dependabot, Snyk |
| A07 | Identity/Authentication Failures | Secure token storage, httpOnly cookies |
| A08 | Data Integrity Failures | SRI for CDNs, integrity checks |
| A09 | Logging/Monitoring Failures | Error boundaries, structured logging |
| A10 | SSRF | Server-side URL validation, allowlists |

## 2. Security Headers — Vercel/vercel.json
```json
{
  "headers": [
    {
      "source": "/(.*)",
      "headers": [
        { "key": "X-Content-Type-Options", "value": "nosniff" },
        { "key": "X-Frame-Options", "value": "DENY" },
        { "key": "X-XSS-Protection", "value": "1; mode=block" },
        { "key": "Referrer-Policy", "value": "strict-origin-when-cross-origin" },
        { "key": "Permissions-Policy", "value": "camera=(), microphone=(), geolocation=()" },
        {
          "key": "Content-Security-Policy",
          "value": "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com; img-src 'self' data: https:; connect-src 'self'"
        },
        { "key": "Strict-Transport-Security", "value": "max-age=31536000; includeSubDomains" }
      ]
    }
  ]
}
```

## 3. Input Validation — Zod Patterns
```tsx
import { z } from 'zod';

// Contact form
const contactSchema = z.object({
  name: z.string().min(2).max(100).trim(),
  email: z.string().email().max(254),
  phone: z.string().regex(/^\+?[\d\s-()]{7,20}$/).optional(),
  message: z.string().min(10).max(5000).trim(),
});

// URL validation
const urlSchema = z.string().url().refine(
  url => ['https:', 'http:'].includes(new URL(url).protocol)
);

// File upload
const imageSchema = z.object({
  type: z.enum(['image/jpeg', 'image/png', 'image/webp']),
  size: z.number().max(5 * 1024 * 1024), // 5MB
});
```

## 4. XSS Prevention (React)
```tsx
// React JSX já escape HTML automaticamente ✅

// CUIDADO com:
// ❌ dangerouslySetInnerHTML — sanitize sempre
import DOMPurify from 'dompurify';
<div dangerouslySetInnerHTML={{
  __html: DOMPurify.sanitize(userContent)
}} />

// ❌ href com javascript:
<a href={url}> // url = "javascript:alert(1)" — sanitize
const safeUrl = url.startsWith('http') ? url : '#';

// ❌ eval() — Nunca usar
// ❌ document.write — Nunca usar
```

## 5. Dependency Scanning
```bash
# Verificar vulnerabilidades
npm audit

# Auto-fix
npm audit fix

# Verificar antes de install
npx socket scan <package-name>

# CI check
npx audit-ci --moderate
```

---

# PARTE II — SEO TÉCNICO

## 6. Meta Tags — Template AILEX
```tsx
function SEOHead({ title, description, image, url }: SEOProps) {
  return (
    <head>
      <title>{title}</title>
      <meta name="description" content={description} />
      <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
      <meta name="theme-color" content="#010610" />
      <link rel="canonical" href={url} />

      {/* Open Graph */}
      <meta property="og:type" content="website" />
      <meta property="og:title" content={title} />
      <meta property="og:description" content={description} />
      <meta property="og:image" content={image} />
      <meta property="og:url" content={url} />

      {/* Twitter */}
      <meta name="twitter:card" content="summary_large_image" />
      <meta name="twitter:title" content={title} />
      <meta name="twitter:description" content={description} />
      <meta name="twitter:image" content={image} />

      {/* Favicon */}
      <link rel="icon" type="image/svg+xml" href="/favicon.svg" />
      <link rel="apple-touch-icon" href="/apple-touch-icon.png" />
    </head>
  );
}
```

## 7. Structured Data (JSON-LD)
```tsx
// Organization
<script type="application/ld+json">{JSON.stringify({
  "@context": "https://schema.org",
  "@type": "Organization",
  "name": "Israeli Foundation",
  "url": "https://israeli-foundation.vercel.app",
  "logo": "https://israeli-foundation.vercel.app/logo.svg",
  "sameAs": ["https://twitter.com/...", "https://instagram.com/..."]
})}</script>

// WebSite with SearchAction
<script type="application/ld+json">{JSON.stringify({
  "@context": "https://schema.org",
  "@type": "WebSite",
  "name": "Site Name",
  "url": "https://...",
  "potentialAction": {
    "@type": "SearchAction",
    "target": "https://.../search?q={search_term_string}",
    "query-input": "required name=search_term_string"
  }
})}</script>

// FAQ
<script type="application/ld+json">{JSON.stringify({
  "@context": "https://schema.org",
  "@type": "FAQPage",
  "mainEntity": faqs.map(faq => ({
    "@type": "Question",
    "name": faq.question,
    "acceptedAnswer": { "@type": "Answer", "text": faq.answer }
  }))
})}</script>
```

## 8. Sitemap & Robots
```tsx
// sitemap.xml — gerar com Vite plugin
// vite.config.ts
import sitemap from 'vite-plugin-sitemap';

export default defineConfig({
  plugins: [sitemap({ hostname: 'https://site.com' })],
});

// robots.txt em /public
```
```
User-agent: *
Allow: /
Sitemap: https://site.com/sitemap.xml
```
```

---

# PARTE III — PERFORMANCE

## 9. Core Web Vitals 2025

| Metric | Target | Como |
|--------|--------|------|
| **LCP** (Largest Contentful Paint) | < 2.5s | Preload hero image, font preload |
| **INP** (Interaction to Next Paint) | < 200ms | Debounce handlers, web workers |
| **CLS** (Cumulative Layout Shift) | < 0.1 | Width/height em imagens, font-display: swap |

## 10. Image Optimization
```tsx
// Responsive images com srcset
<img
  src="/hero-800.webp"
  srcSet="/hero-400.webp 400w, /hero-800.webp 800w, /hero-1200.webp 1200w"
  sizes="(max-width: 639px) 400px, (max-width: 1263px) 800px, 1200px"
  alt="Description"
  width={1200}
  height={600}
  loading="lazy"
  decoding="async"
/>

// Preload hero image (above fold)
<link rel="preload" as="image" href="/hero.webp" type="image/webp" />

// AVIF com WebP fallback
<picture>
  <source srcSet="/hero.avif" type="image/avif" />
  <source srcSet="/hero.webp" type="image/webp" />
  <img src="/hero.jpg" alt="Description" width={1200} height={600} />
</picture>
```

## 11. Font Loading Strategy
```html
<!-- Preload critical variable font -->
<link rel="preload" href="/fonts/InterVariable.woff2" as="font" type="font/woff2" crossorigin />

<!-- Preconnect se usar Google Fonts -->
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
```

```css
/* Font-display para evitar FOIT */
@font-face {
  font-family: 'Playfair Display';
  src: url('/fonts/PlayfairDisplay.woff2') format('woff2');
  font-weight: 400 900;
  font-display: swap;
  unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC;
}
```

## 12. Code Splitting — React
```tsx
import { lazy, Suspense } from 'react';

// Lazy load below-fold sections
const Gallery = lazy(() => import('./components/Gallery'));
const Contact = lazy(() => import('./components/Contact'));
const Footer = lazy(() => import('./components/Footer'));

// Skeleton fallback
<Suspense fallback={<SectionSkeleton />}>
  <Gallery />
</Suspense>
```

## 13. Bundle Analysis
```bash
# Analisar bundle size
npx vite-bundle-visualizer

# Target AILEX: < 120KB JS (gzipped), < 10KB CSS
```

---

# PARTE IV — TESTING

## 14. Component Testing (Vitest)
```tsx
import { render, screen } from '@testing-library/react';
import { describe, it, expect } from 'vitest';

describe('Button', () => {
  it('renders gold button', () => {
    render(<Button variant="gold">Click</Button>);
    expect(screen.getByText('Click')).toBeInTheDocument();
  });

  it('calls onClick', async () => {
    const onClick = vi.fn();
    render(<Button onClick={onClick}>Click</Button>);
    await userEvent.click(screen.getByText('Click'));
    expect(onClick).toHaveBeenCalledOnce();
  });
});
```

## 15. E2E Testing (Playwright)
```tsx
import { test, expect } from '@playwright/test';

test('hero is visible', async ({ page }) => {
  await page.goto('http://localhost:5173');
  const hero = page.locator('h1');
  await expect(hero).toBeVisible();
  // No white screen
  await expect(page.locator('body')).not.toBeEmpty();
});
```

---

*Fontes: OWASP Top 10 (2025), W3C Web Security, MDN Web Docs, web.dev, Chrome UX Report, Vite docs, Vitest docs, Playwright docs — Pesquisa Maio 2026*

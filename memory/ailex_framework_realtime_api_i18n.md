---
name: AILEX Framework — Real-time, API Design & i18n
description: Padrões de sistemas em tempo real, design de APIs, internacionalização e RTL — permanente
type: reference
originSessionId: 47f77096-86cd-4bdc-821e-17a420ab5a0c
---
# AILEX FRAMEWORK — REAL-TIME, API DESIGN & i18n v1.0

Pesquisa: Maio 2026 | Permanente

---

# PARTE I — SISTEMAS EM TEMPO REAL

## 1. WebSocket Patterns (React)

### Socket.io Client
```bash
npm install socket.io-client
```

```tsx
import { io } from 'socket.io-client';
import { useEffect, useState } from 'react';

const socket = io('https://api.example.com', {
  auth: { token: authToken },
  reconnection: true,
  reconnectionDelay: 1000,
  reconnectionAttempts: 5,
});

function useSocket(event: string) {
  const [data, setData] = useState(null);

  useEffect(() => {
    socket.on(event, setData);
    return () => { socket.off(event, setData); };
  }, [event]);

  return data;
}

// Real-time presence
function PresenceIndicator({ userId }: { userId: string }) {
  const online = useSocket(`user:${userId}:status`);
  return (
    <div className={`w-2.5 h-2.5 rounded-full ${online ? 'bg-green-500' : 'bg-gray-600'}`}
      aria-label={online ? 'Online' : 'Offline'} />
  );
}
```

### Real-Time Cursor (Collaboration)
```tsx
function useRemoteCursors(roomId: string) {
  const [cursors, setCursors] = useState<Map<string, Cursor>>(new Map());

  useEffect(() => {
    socket.emit('join-room', roomId);
    socket.on('cursor-move', ({ userId, x, y }) => {
      setCursors(prev => new Map(prev).set(userId, { x, y }));
    });
    socket.on('cursor-leave', ({ userId }) => {
      setCursors(prev => {
        const next = new Map(prev);
        next.delete(userId);
        return next;
      });
    });
    return () => { socket.emit('leave-room', roomId); };
  }, [roomId]);

  return cursors;
}
```

## 2. Server-Sent Events (SSE) — Lightweight Alternative
```tsx
function useSSE<T>(url: string): T | null {
  const [data, setData] = useState<T | null>(null);

  useEffect(() => {
    const source = new EventSource(url);
    source.onmessage = (e) => setData(JSON.parse(e.data));
    source.onerror = () => source.close();
    return () => source.close();
  }, [url]);

  return data;
}

// Notifications stream
const notifications = useSSE<Notification[]>('/api/notifications/stream');
```

## 3. Optimistic Updates Pattern
```tsx
import { useMutation, useQueryClient } from '@tanstack/react-query';

function useUpdateProfile() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data) => fetch('/api/profile', { method: 'PUT', body: JSON.stringify(data) }),
    onMutate: async (newData) => {
      // Cancel refetches
      await queryClient.cancelQueries({ queryKey: ['profile'] });
      // Snapshot previous
      const previous = queryClient.getQueryData(['profile']);
      // Optimistically update
      queryClient.setQueryData(['profile'], (old: any) => ({ ...old, ...newData }));
      return { previous };
    },
    onError: (_err, _vars, context) => {
      // Rollback on error
      queryClient.setQueryData(['profile'], context?.previous);
    },
    onSettled: () => {
      queryClient.invalidateQueries({ queryKey: ['profile'] });
    },
  });
}
```

---

# PARTE II — API DESIGN PATTERNS

## 4. REST API — AILEX Standard
```
GET    /api/v1/resources          # List (paginated)
GET    /api/v1/resources/:id      # Get single
POST   /api/v1/resources          # Create
PUT    /api/v1/resources/:id      # Update full
PATCH  /api/v1/resources/:id      # Update partial
DELETE /api/v1/resources/:id      # Delete
```

### Response Format
```json
{
  "data": { ... },
  "meta": {
    "page": 1,
    "per_page": 20,
    "total": 150,
    "total_pages": 8
  },
  "errors": []
}
```

### Error Format
```json
{
  "errors": [{
    "code": "VALIDATION_ERROR",
    "message": "Email is required",
    "field": "email"
  }]
}
```

## 5. API Client — Type-safe Pattern
```tsx
// api/client.ts
const API_BASE = import.meta.env.VITE_API_URL || '/api/v1';

async function api<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
    ...options,
  });

  if (!res.ok) {
    const error = await res.json().catch(() => ({}));
    throw new ApiError(res.status, error);
  }

  return res.json();
}

// Typed hooks
function useMembers() {
  return useQuery({
    queryKey: ['members'],
    queryFn: () => api<Member[]>('/members'),
    staleTime: 5 * 60 * 1000,
  });
}

function useMember(id: string) {
  return useQuery({
    queryKey: ['members', id],
    queryFn: () => api<Member>(`/members/${id}`),
    enabled: !!id,
  });
}
```

## 6. Rate Limiting — Client Side
```tsx
function rateLimit(fn: Function, delay: number) {
  let lastCall = 0;
  return (...args: any[]) => {
    const now = Date.now();
    if (now - lastCall >= delay) {
      lastCall = now;
      return fn(...args);
    }
  };
}

// Usage: API calls max 1 per second
const throttledSearch = rateLimit(searchAPI, 1000);
```

---

# PARTE III — INTERNATIONALIZATION (i18n)

## 7. react-i18next Setup
```bash
npm install i18next react-i18next i18next-browser-languagedetector
```

```tsx
// i18n.ts
import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';
import LanguageDetector from 'i18next-browser-languagedetector';

i18n
  .use(LanguageDetector)
  .use(initReactI18next)
  .init({
    fallbackLng: 'en',
    supportedLngs: ['en', 'pt', 'es', 'fr', 'he', 'ar'],
    interpolation: { escapeValue: false },
    resources: {
      en: { translation: { hero: { title: 'Welcome', cta: 'Explore' } } },
      pt: { translation: { hero: { title: 'Bem-vindo', cta: 'Explorar' } } },
    },
  });
```

### Usage
```tsx
import { useTranslation } from 'react-i18next';

function Hero() {
  const { t } = useTranslation();
  return (
    <h1>{t('hero.title')}</h1>
    <button>{t('hero.cta')}</button>
  );
}

// Com interpolação
<p>{t('greeting', { name: userName })}</p>

// Com pluralização
<p>{t('items', { count: 5 })}</p>
// "0 items" | "1 item" | "5 items"
```

## 8. RTL Support (Arabic, Hebrew)
```tsx
// html lang + dir
<html lang="he" dir="rtl">

// CSS para RTL
.hero-text {
  text-align: start; /* RTL-aware, não 'left' */
}
.sidebar {
  inset-inline-start: 0; /* RTL-aware, não 'left: 0' */
  border-inline-end: 1px solid; /* RTL-aware, não 'border-right' */
}

/* Tailwind RTL */
/* use start/end em vez de left/right */
<div className="ps-4 pe-8 ms-auto text-start">
```

### RTL Logical Properties (CSS)
```css
/* ❌ Não usar */
left, right, margin-left, padding-right, border-left, text-align: left

/* ✅ Usar */
inset-inline-start, inset-inline-end,
margin-inline-start, padding-inline-end,
border-inline-start, text-align: start

/* Tailwind RTL plugin */
/* npm install tailwindcss-rtl */
<div className="rtl:space-x-reverse">
```

## 9. Date/Number Formatting
```tsx
// Intl API — zero dependências
const dateFormatter = new Intl.DateTimeFormat('pt-BR', {
  year: 'numeric',
  month: 'long',
  day: 'numeric',
});
dateFormatter.format(new Date()); // "4 de maio de 2026"

// Números
const priceFormatter = new Intl.NumberFormat('pt-BR', {
  style: 'currency',
  currency: 'BRL',
});
priceFormatter.format(1500); // "R$ 1.500,00"

// Relative time
const rtf = new Intl.RelativeTimeFormat('en', { numeric: 'auto' });
rtf.format(-1, 'day'); // "yesterday"
rtf.format(3, 'month'); // "in 3 months"
```

## 10. Language Switcher Component
```tsx
function LanguageSwitcher() {
  const { i18n } = useTranslation();
  const languages = [
    { code: 'en', label: 'English', dir: 'ltr' },
    { code: 'pt', label: 'Português', dir: 'ltr' },
    { code: 'he', label: 'עברית', dir: 'rtl' },
    { code: 'ar', label: 'العربية', dir: 'rtl' },
  ];

  const switchLang = (code: string, dir: string) => {
    i18n.changeLanguage(code);
    document.documentElement.dir = dir;
    document.documentElement.lang = code;
  };

  return (
    <select
      value={i18n.language}
      onChange={(e) => {
        const lang = languages.find(l => l.code === e.target.value);
        if (lang) switchLang(lang.code, lang.dir);
      }}
      className="bg-transparent border border-white/10 rounded px-2 py-1 text-sm"
    >
      {languages.map(lang => (
        <option key={lang.code} value={lang.code}>{lang.label}</option>
      ))}
    </select>
  );
}
```

---

# PARTE IV — REAL-TIME UI COMPONENTS

## 11. Live Activity Feed
```tsx
function ActivityFeed() {
  const activities = useSSE<Activity[]>('/api/activities/stream');

  return (
    <div className="space-y-3">
      <AnimatePresence initial={false}>
        {(activities ?? []).map(activity => (
          <motion.div
            key={activity.id}
            initial={{ opacity: 0, height: 0, y: -10 }}
            animate={{ opacity: 1, height: 'auto', y: 0 }}
            exit={{ opacity: 0, height: 0 }}
            transition={{ duration: 0.3 }}
            className="flex items-center gap-3 p-3 bg-white/3 border border-white/6 rounded-lg"
          >
            <div className="w-8 h-8 rounded-full bg-[#C9A84C]/20 flex items-center justify-center">
              <ActivityIcon className="w-4 h-4 text-[#C9A84C]" />
            </div>
            <div>
              <p className="text-sm">{activity.description}</p>
              <time className="text-xs text-[#6b7280]">
                {new Intl.RelativeTimeFormat('en', { numeric: 'auto' })
                  .format(Math.ceil((activity.timestamp - Date.now()) / 60000), 'minute')}
              </time>
            </div>
          </motion.div>
        ))}
      </AnimatePresence>
    </div>
  );
}
```

## 12. Notification Bell com Badge
```tsx
function NotificationBell() {
  const [open, setOpen] = useState(false);
  const count = useSSE<number>('/api/notifications/count');

  return (
    <div className="relative">
      <button onClick={() => setOpen(!open)} className="relative p-2" aria-label={`${count} notifications`}>
        <Bell className="w-5 h-5" />
        {count > 0 && (
          <motion.span
            initial={{ scale: 0 }}
            animate={{ scale: 1 }}
            className="absolute top-1 right-1 w-4 h-4 bg-red-500 text-white text-[10px]
              rounded-full flex items-center justify-center font-bold"
          >
            {count > 9 ? '9+' : count}
          </motion.span>
        )}
      </button>
      <AnimatePresence>
        {open && <NotificationDropdown onClose={() => setOpen(false)} />}
      </AnimatePresence>
    </div>
  );
}
```

---

*Fontes: Socket.io docs, Server-Sent Events (MDN), TanStack Query docs, react-i18next, Intl API (MDN), RTL CSS (W3C), REST API best practices — Pesquisa Maio 2026*

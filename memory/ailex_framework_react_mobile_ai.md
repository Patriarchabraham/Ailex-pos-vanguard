---
name: AILEX Framework — React 19, Mobile/PWA & AI Integration
description: React 19 features, PWA patterns, mobile patterns, AI/ML integration patterns — permanente
type: reference
originSessionId: 47f77096-86cd-4bdc-821e-17a420ab5a0c
---
# AILEX FRAMEWORK — REACT 19, MOBILE/PWA & AI INTEGRATION v1.0

Pesquisa: Maio 2026 | Permanente

---

# PARTE I — REACT 19 PATTERNS

## 1. React 19 Key Features (2024-2026)

### Actions
```tsx
// Server Actions — form submission sem fetch manual
async function handleSubmit(formData: FormData) {
  'use server';
  // Processa no servidor
  await saveToDatabase(formData);
}

<form action={handleSubmit}>
  <input name="email" type="email" required />
  <button type="submit">Submit</button>
</form>

// Client-side useActionState
import { useActionState } from 'react';

function ContactForm() {
  const [state, submitAction, isPending] = useActionState(
    async (prevState, formData) => {
      const error = await validateAndSubmit(formData);
      return error ? { error } : { success: true };
    },
    { error: null, success: false }
  );

  return (
    <form action={submitAction}>
      <input name="email" required />
      {isPending && <Spinner />}
      {state.error && <p role="alert">{state.error}</p>}
      <button type="submit" disabled={isPending}>Send</button>
    </form>
  );
}
```

### use() Hook
```tsx
import { use, Suspense } from 'react';

// Ler promises e contextos directamente
function UserProfile({ userPromise }: { userPromise: Promise<User> }) {
  const user = use(userPromise);
  return <h1>{user.name}</h1>;
}

// Com Suspense boundary
<Suspense fallback={<Skeleton />}>
  <UserProfile userPromise={fetchUser(id)} />
</Suspense>
```

### useFormStatus
```tsx
import { useFormStatus } from 'react-dom';

function SubmitButton() {
  const { pending } = useFormStatus();
  return (
    <button type="submit" disabled={pending}>
      {pending ? 'Submitting...' : 'Submit'}
    </button>
  );
}
```

### useOptimistic
```tsx
import { useOptimistic } from 'react';

function MessageList({ messages, send }) {
  const [optimisticMessages, addOptimistic] = useOptimistic(
    messages,
    (state, newMessage) => [...state, { ...newMessage, sending: true }]
  );

  async function handleSubmit(formData) {
    const message = formData.get('message');
    addOptimistic({ id: crypto.randomUUID(), text: message });
    await send(message);
  }

  return (
    <ul>
      {optimisticMessages.map(msg => (
        <li key={msg.id} style={{ opacity: msg.sending ? 0.6 : 1 }}>
          {msg.text}
        </li>
      ))}
    </ul>
  );
}
```

### Document Metadata
```tsx
// React 19 renderiza <title>, <meta>, <link> em componentes
function BlogPost({ post }) {
  return (
    <article>
      <title>{post.title} | Blog</title>
      <meta name="description" content={post.excerpt} />
      <link rel="canonical" href={`https://site.com/blog/${post.slug}`} />
      <h1>{post.title}</h1>
      {/* content */}
    </article>
  );
}
```

### Ref as Prop (sem forwardRef)
```tsx
// React 19: ref é prop regular, sem forwardRef
function Input({ ref, ...props }) {
  return <input ref={ref} {...props} />;
}

// Uso
<Input ref={inputRef} placeholder="Type..." />;
```

---

## 2. View Transitions API
```tsx
// React 19 suporta view transitions nativas
import { unstable_ViewTransition as ViewTransition } from 'react';

// Cross-fade entre estados
<ViewTransition>
  <img src={currentImage} alt="Gallery" />
</ViewTransition>

// Named transitions
<ViewTransition name="hero-image">
  <img src={product.image} />
</ViewTransition>
```

### CSS View Transitions
```css
/* Customizar transição */
::view-transition-old(root) {
  animation: fade-out 0.3s ease-out;
}
::view-transition-new(root) {
  animation: fade-in 0.3s ease-in;
}

/* Morph específico */
::view-transition-old(hero-image),
::view-transition-new(hero-image) {
  animation: morph 0.5s cubic-bezier(0.25, 0.46, 0.45, 0.94);
}
```

---

# PARTE II — PWA & MOBILE

## 3. PWA Manifest
```json
// public/manifest.json
{
  "name": "Israeli Foundation",
  "short_name": "IF",
  "description": "Premium foundation portal",
  "start_url": "/",
  "display": "standalone",
  "background_color": "#010610",
  "theme_color": "#010610",
  "icons": [
    { "src": "/icon-192.png", "sizes": "192x192", "type": "image/png" },
    { "src": "/icon-512.png", "sizes": "512x512", "type": "image/png" },
    { "src": "/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable" }
  ]
}
```

```html
<!-- index.html -->
<link rel="manifest" href="/manifest.json" />
<meta name="theme-color" content="#010610" />
<meta name="apple-mobile-web-app-capable" content="yes" />
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent" />
```

## 4. Mobile Touch Patterns

### Swipe Gestures
```tsx
import { useSwipeable } from 'react-swipeable';

function Carousel({ items }) {
  const [index, setIndex] = useState(0);

  const handlers = useSwipeable({
    onSwipedLeft: () => setIndex(i => Math.min(i + 1, items.length - 1)),
    onSwipedRight: () => setIndex(i => Math.max(i - 1, 0)),
    preventDefaultTouchmoveEvent: true,
    trackMouse: true,
  });

  return (
    <div {...handlers} className="overflow-hidden">
      <motion.div
        animate={{ x: `-${index * 100}%` }}
        transition={{ type: 'spring', stiffness: 300, damping: 30 }}
        className="flex"
      >
        {items.map(item => (
          <div key={item.id} className="w-full flex-shrink-0">{item.content}</div>
        ))}
      </motion.div>
    </div>
  );
}
```

### Pull to Refresh
```tsx
function usePullToRefresh(onRefresh: () => Promise<void>) {
  const [pulling, setPulling] = useState(false);
  const startY = useRef(0);

  useEffect(() => {
    const handleTouchStart = (e: TouchEvent) => {
      if (window.scrollY === 0) startY.current = e.touches[0].clientY;
    };
    const handleTouchMove = (e: TouchEvent) => {
      if (window.scrollY === 0) {
        const diff = e.touches[0].clientY - startY.current;
        if (diff > 80) setPulling(true);
      }
    };
    const handleTouchEnd = async () => {
      if (pulling) { await onRefresh(); setPulling(false); }
    };

    document.addEventListener('touchstart', handleTouchStart);
    document.addEventListener('touchmove', handleTouchMove);
    document.addEventListener('touchend', handleTouchEnd);
    return () => {
      document.removeEventListener('touchstart', handleTouchStart);
      document.removeEventListener('touchmove', handleTouchMove);
      document.removeEventListener('touchend', handleTouchEnd);
    };
  }, [pulling, onRefresh]);

  return pulling;
}
```

### Safe Area Support
```css
/* Notch / Dynamic Island support */
.app-container {
  padding-top: env(safe-area-inset-top);
  padding-bottom: env(safe-area-inset-bottom);
  padding-left: env(safe-area-inset-left);
  padding-right: env(safe-area-inset-right);
}

/* Bottom bar */
.bottom-bar {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  padding-bottom: env(safe-area-inset-bottom);
}
```

## 5. Performance — Mobile Specific
```tsx
// Adaptive quality based on device
function useDeviceCapability() {
  const [tier, setTier] = useState<'high' | 'medium' | 'low'>('medium');

  useEffect(() => {
    const canvas = document.createElement('canvas');
    const gl = canvas.getContext('webgl');
    if (!gl) { setTier('low'); return; }

    const renderer = gl.getParameter(gl.RENDERER);
    const isHighEnd = /Apple GPU|Adreno [6-9]|Mali-G[7-9]/i.test(renderer);
    setTier(isHighEnd ? 'high' : 'medium');
  }, []);

  return tier;
}

// Adaptive particle count
const tier = useDeviceCapability();
const particleCount = tier === 'high' ? 50 : tier === 'medium' ? 25 : 10;
const enablePostProcessing = tier === 'high';
```

---

# PARTE III — AI INTEGRATION

## 6. AI Chat Widget Component
```tsx
function AIChatWidget() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [isStreaming, setIsStreaming] = useState(false);

  const sendMessage = async () => {
    if (!input.trim()) return;
    const userMsg = { role: 'user' as const, content: input };
    setMessages(prev => [...prev, userMsg]);
    setInput('');
    setIsStreaming(true);

    try {
      const res = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ messages: [...messages, userMsg] }),
      });

      const reader = res.body?.getReader();
      const decoder = new TextDecoder();
      let assistantMsg = { role: 'assistant' as const, content: '' };
      setMessages(prev => [...prev, assistantMsg]);

      while (reader) {
        const { done, value } = await reader.read();
        if (done) break;
        const chunk = decoder.decode(value);
        assistantMsg.content += chunk;
        setMessages(prev => [...prev.slice(0, -1), { ...assistantMsg }]);
      }
    } finally {
      setIsStreaming(false);
    }
  };

  return (
    <div className="fixed bottom-4 right-4 w-96 h-[500px] bg-[#0f1015]
      border border-white/10 rounded-2xl flex flex-col overflow-hidden shadow-2xl z-50">
      {/* Header */}
      <div className="px-4 py-3 border-b border-white/6 flex items-center gap-3">
        <div className="w-8 h-8 rounded-full bg-gradient-to-br from-[#C9A84C] to-[#8B6914]" />
        <span className="text-sm font-medium">AI Assistant</span>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.map((msg, i) => (
          <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div className={`max-w-[80%] px-3 py-2 rounded-xl text-sm ${
              msg.role === 'user'
                ? 'bg-[#C9A84C] text-black'
                : 'bg-white/5 text-white'
            }`}>
              {msg.content}
              {isStreaming && i === messages.length - 1 && msg.role === 'assistant' && (
                <span className="inline-block w-1.5 h-4 bg-[#C9A84C] ml-1 animate-pulse" />
              )}
            </div>
          </div>
        ))}
      </div>

      {/* Input */}
      <div className="p-3 border-t border-white/6">
        <div className="flex gap-2">
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && !e.shiftKey && sendMessage()}
            placeholder="Ask anything..."
            className="flex-1 bg-white/5 border border-white/10 rounded-lg px-3 py-2
              text-sm outline-none focus:border-[#C9A84C]/50"
          />
          <button onClick={sendMessage} disabled={isStreaming}
            className="px-4 py-2 bg-[#C9A84C] text-black rounded-lg text-sm font-medium
              disabled:opacity-50">
            Send
          </button>
        </div>
      </div>
    </div>
  );
}
```

## 7. Streaming Response Pattern (API)
```tsx
// API route — streaming response
export async function POST(req: Request) {
  const { messages } = await req.json();

  const response = await fetch('https://api.anthropic.com/v1/messages', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'x-api-key': process.env.ANTHROPIC_API_KEY!,
      'anthropic-version': '2023-06-01',
    },
    body: JSON.stringify({
      model: 'claude-sonnet-4-6',
      max_tokens: 1024,
      stream: true,
      messages,
    }),
  });

  // Stream proxy
  const stream = new ReadableStream({
    async start(controller) {
      const reader = response.body!.getReader();
      const decoder = new TextDecoder();

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value);
        const lines = chunk.split('\n').filter(l => l.startsWith('data: '));

        for (const line of lines) {
          const data = JSON.parse(line.slice(6));
          if (data.type === 'content_block_delta') {
            controller.enqueue(new TextEncoder().encode(data.delta.text));
          }
        }
      }
      controller.close();
    },
  });

  return new Response(stream, {
    headers: { 'Content-Type': 'text/plain; charset=utf-8' },
  });
}
```

## 8. Image Generation (ChatGPT Bridge)
```tsx
// Usando MCP chatgpt-bridge
// Geração de imagem via subscrição ChatGPT
async function generateImage(prompt: string): Promise<string> {
  // AILEX já tem: mcp__chatgpt-bridge__generate_image
  // Retorna path absoluto do PNG gerado
  return `/generated/${Date.now()}.png`;
}

// Com prompt engineering para design
const designPrompt = `
  Premium luxury website hero section,
  dark navy background (#010610),
  gold accents (#C9A84C),
  elegant serif typography,
  glassmorphism UI elements,
  subtle particle effects,
  4K resolution, photorealistic mockup
`;
```

---

*Fontes: React 19 docs, View Transitions API (Chrome), PWA docs (web.dev), react-swipeable, WebGPU spec, Anthropic API docs — Pesquisa Maio 2026*

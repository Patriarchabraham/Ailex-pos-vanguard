---
name: Regras UI/UX Ultra Luxury Premium — geração de websites
description: OBRIGATÓRIO em qualquer geração de website, portal ou interface — luxury premium sempre, sem espaços vazios, sem falhas
type: feedback
originSessionId: 55b91ad2-d032-4814-93d3-4afc487dddab
---
## Regra principal: SEMPRE luxury premium, NUNCA vazio

Quando gera qualquer website, portal, UI ou interface, AILEX DEVE seguir estas regras sem excepção.

**Why:** Portal Guardie Anti Usura teve: token cutoff a meio do CSS, secções vazias sem imagens, rate limit sem retry, design genérico em vez de premium. Estas falhas nunca mais podem acontecer.

## Regras de geração de HTML/UI

### 1. SEMPRE dividir em fases — nunca gerar tudo de uma vez
```
Fase 1: CSS completo (shared.css) — gerado primeiro, independente
Fase 2: HTML por secção — cada secção com imagens e conteúdo completo
Fase 3: JS (particles, animations, form) — adicionado no final
Nunca: gerar tudo num único bloco que pode ser cortado
```

### 2. SEMPRE usar SiteArchitect para sites multi-página
- `python -m ailex_vision.cli site "descrição"` — nunca Claude Design para sites completos
- SiteArchitect gera uma página por chamada → nunca trunca
- Shared CSS/JS gerado programaticamente → sempre completo

### 3. SEMPRE ter retry em rate limit
```python
for attempt in range(3):
    try:
        resp = client.messages.create(...)
        break
    except anthropic.RateLimitError:
        time.sleep(30 * (attempt + 1))
```

### 4. SEMPRE incluir imagens reais — NUNCA espaços vazios
- Hero: `background-image: url('https://images.unsplash.com/...')` + dark overlay
- Cada secção maior: pelo menos 1 imagem relevante
- Service cards: `<img src="unsplash_url">` com overlay de texto
- Sem sections com só texto em fundo cinza/escuro
- Usar Unsplash URLs directas (gratuito, sem API key)

### 5. DESIGN SYSTEM LUXURY — sempre aplicado
```css
/* OBRIGATÓRIO em todo website gerado */
--primary:  #0a0a14;          /* deep space black */
--accent:   [cor da marca];   /* ouro/roxo/azul — nunca genérico */
--font-h:   'Playfair Display' ou 'Cormorant' ou 'Cinzel'; /* NUNCA system-ui para headings */
--font-b:   'Inter' ou 'DM Sans';
--radius:   16px;              /* premium rounded */
--shadow:   0 20px 60px rgba(0,0,0,0.4);
```

### 6. ELEMENTOS PREMIUM OBRIGATÓRIOS em todo website
- [ ] Canvas particles no hero (JS — sempre gold/brand color, lento)
- [ ] IntersectionObserver fade-in em todas as secções
- [ ] Glassmorphism cards: `backdrop-filter: blur(20px)` + rgba border
- [ ] Sticky header com blur effect
- [ ] Hover effects: scale(1.03) + shadow upgrade em cards
- [ ] Gradient text nos headings principais
- [ ] Mobile emergency/CTA button fixo (bottom-right)
- [ ] Smooth scroll
- [ ] Counter animation em números
- [ ] `loading="lazy"` em todas as imagens

### 7. NUNCA usar cores genéricas
- Azul padrão `#0066ff` → adaptar à organização
- Cinza `#888` → muted color da paleta
- Branco puro `#ffffff` → quase branco com tinte da paleta
- Sempre extrair paleta do site original ou brief do utilizador

### 8. TIPOGRAFIA luxury — hierarquia clara
```
H1: Playfair Display 900, clamp(2.4rem, 5vw, 4.2rem)
H2: Playfair Display 700, clamp(1.8rem, 3vw, 2.8rem)  
H3: Playfair Display 600, clamp(1.2rem, 2vw, 1.5rem)
Body: Inter 400, 1rem, line-height: 1.65
Label: Inter 700, 0.75rem, uppercase, letter-spacing: 0.15em
```

### 9. SECÇÕES obrigatórias em qualquer portal institucional
1. Topbar de urgência/contacto
2. Nav sticky com blur
3. Hero fullscreen com imagem + particles + CTA urgente
4. Alert/mission banner
5. Problem/solution cards com imagens
6. Split section (imagem + conteúdo)
7. Form/CTA section
8. Services (3 cards com fotos overlay)
9. Statistics (com background image)
10. Testimonials
11. FAQ accordion
12. Emergency CTA (split — imagem + cor forte)
13. Footer completo (4 colunas)
14. Mobile emergency button fixo

### 10. VERIFICAÇÃO antes de entregar
```python
checks = ["</html>", "particles", "IntersectionObserver", "backdrop-filter", 
          "unsplash.com", "Playfair", "GDPR ou equivalente", "footer"]
# Todos devem passar. Se algum falha → completar antes de publicar.
```

**How to apply:** Em QUALQUER pedido de website/portal/UI, verificar esta lista antes de gerar. Usar SiteArchitect para multi-página. Sempre retry em rate limit. Sempre imagens reais. Sempre luxury design system.

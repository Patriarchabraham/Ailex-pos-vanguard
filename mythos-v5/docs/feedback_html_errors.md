---
name: Erros de geração de websites — aprendizados e prevenção permanente
description: 8 bugs reais encontrados em produção. Regras para nunca repetir. OBRIGATÓRIO ler antes de gerar qualquer website.
type: feedback
originSessionId: 55b91ad2-d032-4814-93d3-4afc487dddab
---
## Regras permanentes — 8 erros reais de produção

### E001 — CRÍTICO: Markdown fence leak (```html visível na página)
**Sintoma:** O texto literal ` ```html ` ou ` ```css ` aparece na página do browser.
**Causa:** Claude envolve output em blocos markdown por defeito. Sem strip → aparece como texto.
**Why:** Custou 2 deploys quebrados e uma reclamação do utilizador.
**Fix:**
```python
def strip_fences(html: str) -> str:
    html = re.sub(r'(<style[^>]*>)\s*```\w*\s*', r'\1\n', html)
    html = re.sub(r'```\s*(</style>)', r'\1', html)
    html = re.sub(r'(</head>\s*<body>)\s*```\w*\s*', r'\1\n', html)
    html = re.sub(r'^\s*```\w*\s*$', '', html, flags=re.MULTILINE)
    return html
```
**How to apply:** Chamar `strip_fences()` em TODOS os geradores ANTES de salvar. Verificar `'```' not in html`.

---

### E002 — CRÍTICO: Contadores a mostrar "0" (nunca animam)
**Sintoma:** Todos os `data-count` mostram "0". Nunca animam para os valores reais.
**Causa:** `IntersectionObserver` observava `[data-animate]`. Os `[data-count]` estavam FORA desses containers. IO nunca disparava para eles.
**Why:** Bug subtil — o código parece correcto mas o DOM structure quebra a lógica.
**Fix:**
```js
// ERRADO — observa [data-animate], mas [data-count] pode estar fora
io = new IntersectionObserver(...);
querySelectorAll('[data-animate]').forEach(el => io.observe(el));

// CORRECTO — observer separado para [data-count] directamente
const counterObserver = new IntersectionObserver(entries => {
  entries.forEach(e => { if(e.isIntersecting) animateCounter(e.target) });
}, {threshold: 0.3});
querySelectorAll('[data-count]').forEach(el => counterObserver.observe(el));

// Hero counters: disparam no load (já estão no viewport)
window.addEventListener('load', () => {
  querySelectorAll('.hero [data-count]').forEach(el => setTimeout(() => animateCounter(el), 800));
});
```
**How to apply:** SEMPRE usar `counterObserver` separado. NUNCA depender de `[data-animate]` para counters.

---

### E003 — CRÍTICO: HTML truncado a meio (token cutoff)
**Sintoma:** Site carrega sem HTML body, apenas CSS incompleto. Sem `</html>`.
**Causa:** `max_tokens=8192` insuficiente para site completo. Claude corta a meio da geração.
**Fix:** Geração faseada — CSS → HTML body → JS, cada um em chamada separada com `max_tokens=10000+`.
**Verify:** Sempre verificar `'</html>' in html` antes de salvar.
**How to apply:** SEMPRE usar `SiteArchitect` para sites completos. NUNCA tentar gerar tudo num único bloco.

---

### E004 — ALTO: Rate limit sem retry (geração falha silenciosamente)
**Sintoma:** `429 RateLimitError` → geração falha completamente, utilizador não vê nada.
**Fix:**
```python
RETRY_DELAYS = [30, 60, 120]  # segundos
for attempt, delay in enumerate([0] + RETRY_DELAYS):
    if delay: time.sleep(delay)
    try:
        resp = client.messages.create(...)
        break
    except anthropic.RateLimitError:
        if attempt >= len(RETRY_DELAYS): raise
```
**How to apply:** TODOS os `client.messages.create()` devem usar retry wrapper.

---

### E005 — ALTO: Secções vazias sem imagens
**Sintoma:** Cards com fundo cinza, sem fotos. Parece placeholder inacabado.
**Causa:** Prompt não especificava URLs de imagens. Claude gerava HTML sem `<img>`.
**Fix:** SEMPRE incluir lista de URLs Unsplash no prompt. Verificar `img count >= 5`.
**Library:** Usar `UNSPLASH_LIBRARY` do `luxury_generator.py` (15 imagens pré-seleccionadas por contexto).
**How to apply:** Injectar no prompt: "Use THESE exact image URLs: [lista]". Verificar após geração.

---

### E006 — MÉDIO: Decimal counter truncado (4.9 → mostra "4")
**Sintoma:** Rating de 4.9 mostra "4" porque `parseInt('4.9') = 4`.
**Fix:**
```js
function animateCounter(el) {
  if(el.classList.contains('stat-decimal')) {
    el.textContent = el.dataset.real || '4.9';  // mostrar texto literal
    return;
  }
  // ... resto da animação normal
}
```
**How to apply:** Detectar `data-count` com valor decimal → classe `stat-decimal` + `data-real="4.9"`.

---

### E007 — ALTO: Pessoa errada com foto errada
**Sintoma:** VP Fanny tinha foto de VP Claudia. Pessoas mapeadas na ordem errada.
**Causa:** Mapeamento por ordem de aparecimento no HTML, não por contexto semântico.
**Fix:** `web_capture.py` analisa `alt` text e texto vizinho de cada `<img>` para identificar quem é quem.
**How to apply:** SEMPRE verificar contexto HTML ao usar fotos de pessoas reais. Usar `img.url` + texto vizinho.

---

### E008 — ALTO: Estilo ignorado — design errado para o contexto
**Sintoma:** Site de fundação diplomática ficou "espaço futurístico". Completamente fora do contexto.
**Causa:** Prompt não analisou o site original antes de gerar.
**Fix:** Pipeline correcto:
1. `WebCapture.capture(url)` — extrair cores, fontes, layout original
2. `DesignSystemExtractor.extract(snap)` — extrair tokens
3. Injectar tokens no prompt: "Preserve: primary=#003388, font=DM Sans, tone=diplomatic"
4. Só então gerar
**How to apply:** SEMPRE: analyse → extract → inject → generate. NUNCA gerar cego a partir de uma descrição vaga.

---

## QA Automático — OBRIGATÓRIO antes de qualquer deploy

```python
from ailex_vision.html_qa import qa_before_deploy

# Antes de vercel --prod:
if not qa_before_deploy('website.html', auto_fix=True):
    print("DEPLOY BLOCKED — fix issues first")
    exit(1)

# Ou inline:
from ailex_vision.html_qa import HTMLQualityAssurance
report = HTMLQualityAssurance().validate(html)
if not report.deployable:
    raise Exception(f"QA failed: {report.critical} critical issues")
```

**23 checks automáticos** (7 CRITICAL + 5 HIGH + 4 MEDIUM + 7 LOW):
- C001: HTML has </html> (token cutoff detection)
- C002: No markdown fences (E001)
- C003: Has complete <body>
- C004: UTF-8 charset
- C005: Counter observer watches [data-count] directly (E002)
- C006: No unfilled JS placeholders {a} (E006 variant)
- C007: Form has submit handler
- H001: Has real images (E005)
- ... e mais 15 checks

**Score 100/100 = deployable. Qualquer CRITICAL = blocked.**

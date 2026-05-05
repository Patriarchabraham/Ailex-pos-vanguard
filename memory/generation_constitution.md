---
name: Zero-Bug Constitution
description: 10 regras permanentes para código sem bugs + 9 erros reais — optimizado GLM-5.1
type: feedback
originSessionId: f65b6ee6-7187-4c49-af68-c56676c11013
---
## 10 Regras Permanentes

1. **Counters com valores reais** — Nunca default "0". Usar valores reais do contexto.
2. **Hero visibility** — JS define opacity, não CSS. Garantir hero visível sem scroll.
3. **ContentGuard** — Imagens verificadas antes de usar. Nunca adivinhar Unsplash IDs.
4. **Página completa** — Cada página 100% funcional, sem secções vazias.
5. **Mobile-first** — Design para 375px primeiro, depois escalar.
6. **Imagens contextuais** — Verificar que imagem corresponde ao conteúdo.
7. **Sem markdown fences** — Nunca mostrar ```html no output renderizado.
8. **Token cutoff prevention** — Conteúdo longo = dividir em componentes.
9. **Rate limit retry** — API falha = retry com backoff, não crashar.
10. **Links válidos** — Verificar todos os links antes de usar.

## 9 Erros Reais (Produção)
1. Markdown fence leaks — ```html visível na página
2. Counter defaults mostrando "0"
3. Token cutoff causando HTML truncado
4. Rate limit failures sem retry
5. Secções vazias sem imagens
6. Imagens fora de contexto
7. Fotos de pessoas erradas
8. Styling incorrecto para o contexto
9. Unsplash IDs adivinhados sem verificação

**Why:** Cada erro causou problemas em produção real.
**How to apply:** Checklist das 10 regras + 9 erros antes de qualquer deploy.

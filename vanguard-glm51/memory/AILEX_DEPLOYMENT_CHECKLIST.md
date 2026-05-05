---
name: Deployment Checklist
description: Checklist permanente para evitar white screen e falhas — optimizado GLM-5.1
type: feedback
originSessionId: f65b6ee6-7187-4c49-af68-c56676c11013
---
## Checklist Pré-Deploy

### Build
- [ ] `npm run build` sem erros TypeScript
- [ ] Sem imports não utilizados (TS6133)
- [ ] CSS importado correctamente no entry point
- [ ] Dependências todas instaladas

### Assets
- [ ] Imagens em /public/assets/ existem
- [ ] Fontes Google carregam
- [ ] Logo presente em /public/

### Configuração
- [ ] vercel.json com rewrites para SPA
- [ ] tailwind.config.js com content paths
- [ ] vite.config.ts correcto

### Deploy
- [ ] Build local passa antes de `vercel --prod`
- [ ] Usar `npx vercel --prod --yes`
- [ ] Verificar URL de produção após deploy

## Erros Comuns
1. White screen → CSS não importado ou imports quebrados
2. 404 on refresh → vercel.json sem rewrites
3. Missing images → caminhos incorrectos
4. Build fail → TypeScript unused imports

**Why:** White screen em produção por CSS import ordering.
**How to apply:** Sempre verificar checklist antes de deploy.

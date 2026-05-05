# Instalação — Passo a Passo

## Requisitos

| Requisito | Versão mínima | Notas |
|---|---|---|
| Python | 3.10+ | Testar com `python3 --version` |
| pip | qualquer | Incluído com Python |
| anthropic SDK | 0.40.0+ | **Opcional** — modo demo funciona sem |
| ANTHROPIC_API_KEY | — | **Opcional** — necessário para modo real |

---

## Passo 1 — Clonar o repositório

```bash
git clone https://github.com/Patriarchabraham/ailex.git
cd ailex
```

---

## Passo 2 — Instalar dependências

```bash
pip install -r requirements.txt
```

Contém apenas: `anthropic>=0.40.0`

> **Sem pip?** O AILEX funciona em modo demo sem qualquer dependência.
> Basta ter Python 3.10+.

---

## Passo 3 — Configurar a API key (opcional)

Para usar o modo real com chamadas Claude:

```bash
# Linux / macOS / Termux
export ANTHROPIC_API_KEY=sk-ant-...

# Windows (PowerShell)
$env:ANTHROPIC_API_KEY = "sk-ant-..."

# Permanente (adicionar ao ~/.bashrc ou ~/.zshrc)
echo 'export ANTHROPIC_API_KEY=sk-ant-...' >> ~/.bashrc
source ~/.bashrc
```

> Sem API key → o sistema activa automaticamente o modo demo (simulação contextual).
> Tudo funciona, mas os agentes não chamam Claude de verdade.

---

## Passo 4 — Verificar instalação

```bash
# Teste 1: demo mode (deve imprimir uma linha com ACT=...)
python3 -c "
from v6 import AILEXv6Pipeline
p = AILEXv6Pipeline(demo=True)
r = p.process('fix broken login')
print(p.report(r, fmt='concise'))
"
```

Resultado esperado:
```
⚡ AILEX v6.0.0 [⚙ DEMO] | bug T=4 ACT=99.9% quality=0.72 chaos=NONE ~19200 tok 0.0s
```

```bash
# Teste 2: unit tests v6 (21 testes)
python -m unittest v6.tests -v
```

Resultado esperado:
```
Ran 21 tests in 0.016s
OK
```

```bash
# Teste 3: core monolítico (29 testes)
python ailex_mythos_core.py --test
```

---

## Passo 5 — Primeiro uso real

Com `ANTHROPIC_API_KEY` configurado:

```bash
# v6 com hierarquia + crítica constitucional
python3 -c "
from v6 import AILEXv6Pipeline
p = AILEXv6Pipeline()
r = p.process('fix broken login in React app')
print(p.report(r))
"
```

```bash
# Core monolítico com demo pré-definido
python ailex_mythos_core.py --demo
```

```bash
# CLI
python run.py 'add OAuth login' --agents DEX QUINN ARIA --domain feature
```

---

## Instalação em Termux (Android)

```bash
# Actualizar packages
pkg update && pkg upgrade

# Instalar Python
pkg install python

# Clonar
git clone https://github.com/Patriarchabraham/ailex.git
cd ailex

# Instalar SDK
pip install anthropic

# Configurar key
export ANTHROPIC_API_KEY=sk-ant-...

# Testar
python -m unittest v6.tests -v
```

---

## Resolução de problemas

### `ModuleNotFoundError: No module named 'anthropic'`

```bash
pip install anthropic
# ou
pip3 install anthropic
```

O AILEX funciona sem o módulo em modo demo. Se quiser apenas testar:
```bash
python3 -c "from v6 import AILEXv6Pipeline; p = AILEXv6Pipeline(demo=True); r = p.process('fix login'); print(r.final_confidence)"
```

### `No module named 'v6'`

Certificar que está na raiz do repositório:
```bash
cd /path/to/ailex
python3 -c "from v6 import AILEXv6Pipeline"
```

### `asyncio.run() cannot be called when another event loop is running`

Em Jupyter notebooks ou ambientes com event loop activo:
```python
import nest_asyncio
nest_asyncio.apply()
pipeline = AILEXv6Pipeline(demo=True)
```

### API key inválida ou sem créditos

O sistema faz fallback automático para demo mode:
```
Mode: ⚙ DEMO (sem API key ou chave inválida)
```

---

## Estrutura de ficheiros após instalação

```
ailex/                   ← directório raiz
├── v6/                  ← versão actual
├── v5/                  ← versão anterior
├── v4/                  ← versão anterior
├── ailex_mythos_core.py ← core standalone
├── run.py               ← CLI
└── docs/                ← documentação
```

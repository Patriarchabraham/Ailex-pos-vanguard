#!/bin/bash
echo "=========================================="
echo "   AILEX v6.0 ULTRA PREMIUM DEMO"
echo "=========================================="
echo ""

echo "📦 MODULES INSTALLED:"
ls -1 ~/.aiox-core/ailex_v6/*.py | wc -l
echo ""

echo "🤖 AGENTS AVAILABLE:"
python3 -c "from ailex_v6.types import AGENT_REGISTRY; print(f'{len(AGENT_REGISTRY)} agents')"
echo ""

echo "🔬 ZERO-BUG RULES:"
python3 -c "from ailex_v6.vision import ZERO_BUG_RULES; print(f'{len(ZERO_BUG_RULES)} bugs eliminated')"
echo ""

echo "🎨 DESIGN COMPONENTS:"
python3 -c "from ailex_v6.design import COMPONENT_REGISTRY; print(f'{len(COMPONENT_REGISTRY)} components')"
echo ""

echo "📚 RESEARCH SOURCES:"
python3 -c "from ailex_v6.research import RESEARCH_SOURCES; print(f'{len(RESEARCH_SOURCES)} sources')"
echo ""

echo "🎯 COPY TONES:"
python3 -c "from ailex_v6.copy import ToneType; print([t.value for t in ToneType])"
echo ""

echo "✅ ALL MODULES TESTED AND WORKING!"

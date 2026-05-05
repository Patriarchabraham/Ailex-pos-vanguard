import { useMemo } from 'react'

/**
 * AILEX Aura Shader Presets
 * CSS-based aurora effects for high-end backgrounds.
 */
export function useAuraEffect(variant: 'crimson' | 'gold' | 'void' = 'crimson') {
  const styles = useMemo(() => {
    const presets = {
      crimson: {
        background: 'radial-gradient(circle at 50% 50%, rgba(204,0,0,0.15) 0%, rgba(3,3,6,1) 70%)',
        animation: 'aura-pulse 8s ease-in-out infinite'
      },
      gold: {
        background: 'radial-gradient(circle at 20% 30%, rgba(212,175,55,0.1) 0%, rgba(3,3,6,1) 60%)',
        animation: 'aura-pulse 12s ease-in-out infinite reverse'
      },
      void: {
        background: 'linear-gradient(180deg, #030306 0%, #08080c 100%)',
        animation: 'none'
      }
    }
    return presets[variant]
  }, [variant])

  return styles
}

// Global CSS for Aura (should be injected in main.css)
export const auraGlobalCSS = `
@keyframes aura-pulse {
  0%, 100% { opacity: 0.8; transform: scale(1); }
  50% { opacity: 1; transform: scale(1.05); }
}
`

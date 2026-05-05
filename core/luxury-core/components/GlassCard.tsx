import React from 'react'
import { motion } from 'framer-motion'

interface GlassCardProps {
  children: React.ReactNode
  intensity?: number
  className?: string
}

/**
 * AILEX GlassCard
 * High-end glassmorphism container with optimized backdrop blur.
 */
export const GlassCard: React.FC<GlassCardProps> = ({ children, intensity = 12, className = "" }) => {
  return (
    <motion.div
      whileHover={{ scale: 1.01, borderColor: 'rgba(204,0,0,0.3)' }}
      style={{
        background: 'rgba(255, 255, 255, 0.01)',
        backdropFilter: `blur(${intensity}px)`,
        WebkitBackdropFilter: `blur(${intensity}px)`,
        border: '1px solid rgba(255, 255, 255, 0.05)',
        borderRadius: '12px',
        padding: '1.5rem',
        boxShadow: '0 8px 32px 0 rgba(0, 0, 0, 0.37)',
      }}
      className={className}
    >
      {children}
    </motion.div>
  )
}

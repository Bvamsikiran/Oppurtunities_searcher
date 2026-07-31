'use client'

import { useEffect, useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { CheckCircle2Icon, Loader2Icon, SparklesIcon, AlertCircleIcon } from 'lucide-react'
import { Button } from '@/components/ui/button'

export interface LiveProgressProps {
  currentStatus: string
  logs: { status: string, timestamp: number }[]
  onCancel?: () => void
}

const STAGES = [
  { label: 'Searching databases', icon: '🔍' },
  { label: 'Scanning opportunities', icon: '📡' },
  { label: 'Running AI analysis', icon: '🧠' },
  { label: 'Generating insights', icon: '✨' },
  { label: 'Personalizing results', icon: '🎯' },
]

const TIMEOUT_SECONDS = 90

export function LiveProgress({ currentStatus, logs, onCancel }: LiveProgressProps) {
  const [elapsed, setElapsed] = useState(0)
  const [pulseDot, setPulseDot] = useState(0)

  // Elapsed timer
  useEffect(() => {
    const id = setInterval(() => setElapsed(s => s + 1), 1000)
    return () => clearInterval(id)
  }, [])

  // Animated cycling dots for "thinking"
  useEffect(() => {
    const id = setInterval(() => setPulseDot(d => (d + 1) % 3), 500)
    return () => clearInterval(id)
  }, [])

  const isTimedOut = elapsed >= TIMEOUT_SECONDS

  const progressPercent = Math.min(95, (logs.length / 8) * 100)

  return (
    <div className="w-full max-w-xl mx-auto space-y-8 px-4">

      {/* Hero animation block */}
      <div className="text-center space-y-4">
        <div className="relative inline-flex items-center justify-center">
          {/* Outer pulse rings */}
          <motion.div
            className="absolute w-24 h-24 rounded-full bg-blue-400/20"
            animate={{ scale: [1, 1.6, 1], opacity: [0.6, 0, 0.6] }}
            transition={{ duration: 2.5, repeat: Infinity, ease: 'easeInOut' }}
          />
          <motion.div
            className="absolute w-24 h-24 rounded-full bg-blue-400/10"
            animate={{ scale: [1, 2, 1], opacity: [0.4, 0, 0.4] }}
            transition={{ duration: 2.5, repeat: Infinity, ease: 'easeInOut', delay: 0.5 }}
          />
          {/* Core icon */}
          <motion.div
            className="relative w-20 h-20 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-2xl flex items-center justify-center shadow-xl shadow-blue-500/30"
            animate={{ rotate: [0, 5, -5, 0] }}
            transition={{ duration: 4, repeat: Infinity, ease: 'easeInOut' }}
          >
            <SparklesIcon className="w-10 h-10 text-white" />
          </motion.div>
        </div>

        <div>
          <h2 className="text-2xl font-bold text-slate-900 dark:text-slate-50">
            AI Agent Working
            <span className="inline-flex gap-0.5 ml-1">
              {[0, 1, 2].map(i => (
                <motion.span
                  key={i}
                  className="w-1.5 h-1.5 rounded-full bg-blue-500 inline-block"
                  animate={{ opacity: pulseDot === i ? 1 : 0.2, y: pulseDot === i ? -3 : 0 }}
                  transition={{ duration: 0.3 }}
                />
              ))}
            </span>
          </h2>
          <p className="text-slate-500 mt-1 text-sm">
            {isTimedOut
              ? 'Taking longer than expected. The AI may be processing a large dataset.'
              : 'Hunting for personalised opportunities across the web...'}
          </p>
        </div>
      </div>

      {/* Progress bar */}
      <div className="space-y-2">
        <div className="flex justify-between text-xs text-slate-400">
          <span>Progress</span>
          <span>{elapsed}s elapsed</span>
        </div>
        <div className="w-full h-2 bg-slate-200 dark:bg-slate-800 rounded-full overflow-hidden">
          <motion.div
            className="h-full bg-gradient-to-r from-blue-500 to-indigo-500 rounded-full"
            initial={{ width: '2%' }}
            animate={{ width: `${progressPercent}%` }}
            transition={{ duration: 0.8, ease: 'easeOut' }}
          />
        </div>
      </div>

      {/* Activity log */}
      <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-2xl p-5 shadow-sm space-y-3">
        <p className="text-xs font-semibold text-slate-400 uppercase tracking-wide mb-2">Live Activity</p>
        <AnimatePresence initial={false}>
          {logs.length === 0 && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="flex items-center gap-3 text-sm text-slate-400"
            >
              <Loader2Icon className="w-4 h-4 animate-spin text-blue-500 shrink-0" />
              Initializing AI pipeline...
            </motion.div>
          )}
          {logs.map((log, i) => {
            const isLast = i === logs.length - 1
            return (
              <motion.div
                key={log.timestamp + log.status}
                initial={{ opacity: 0, x: -16, filter: 'blur(4px)' }}
                animate={{ opacity: 1, x: 0, filter: 'blur(0px)' }}
                transition={{ type: 'spring', stiffness: 300, damping: 25 }}
                className="flex items-center gap-3"
              >
                <div className="w-5 h-5 flex items-center justify-center shrink-0">
                  {isLast
                    ? <Loader2Icon className="w-4 h-4 text-blue-500 animate-spin" />
                    : <CheckCircle2Icon className="w-4 h-4 text-green-500" />
                  }
                </div>
                <span className={`text-sm font-medium ${isLast ? 'text-slate-900 dark:text-slate-100' : 'text-slate-400 dark:text-slate-500 line-through'}`}>
                  {log.status}
                </span>
              </motion.div>
            )
          })}
        </AnimatePresence>
      </div>

      {/* Timeout warning + cancel */}
      {isTimedOut && onCancel && (
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-amber-50 dark:bg-amber-950/30 border border-amber-200 dark:border-amber-800 rounded-xl p-4 flex items-start gap-3"
        >
          <AlertCircleIcon className="w-5 h-5 text-amber-500 shrink-0 mt-0.5" />
          <div className="flex-1">
            <p className="text-sm font-semibold text-amber-800 dark:text-amber-400">Taking too long?</p>
            <p className="text-xs text-amber-600 dark:text-amber-500 mt-0.5">
              The AI pipeline is still running. You can wait or cancel and try again.
            </p>
          </div>
          <Button size="sm" variant="outline" className="shrink-0 border-amber-300 text-amber-700 hover:bg-amber-100" onClick={onCancel}>
            Cancel
          </Button>
        </motion.div>
      )}
    </div>
  )
}

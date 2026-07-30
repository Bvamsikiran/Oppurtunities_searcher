import { motion, AnimatePresence } from 'framer-motion'
import { CheckCircle2Icon, Loader2Icon, SparklesIcon } from 'lucide-react'

export interface LiveProgressProps {
  currentStatus: string
  logs: { status: string, timestamp: number }[]
}

export function LiveProgress({ currentStatus, logs }: LiveProgressProps) {
  return (
    <div className="w-full max-w-2xl mx-auto space-y-6">
      <div className="text-center space-y-2 mb-12">
        <div className="inline-flex items-center justify-center p-3 bg-blue-100 dark:bg-blue-900/30 rounded-2xl mb-4">
          <SparklesIcon className="w-8 h-8 text-blue-600 dark:text-blue-400" />
        </div>
        <h2 className="text-2xl font-semibold">AI Agent Working</h2>
        <p className="text-slate-500">Your personalized autonomous career agent is hunting for opportunities...</p>
      </div>

      <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-6 shadow-sm">
        <div className="space-y-4">
          <AnimatePresence initial={false}>
            {logs.map((log, i) => {
              const isLast = i === logs.length - 1
              return (
                <motion.div
                  key={log.timestamp + log.status}
                  initial={{ opacity: 0, y: 10, filter: 'blur(4px)' }}
                  animate={{ opacity: 1, y: 0, filter: 'blur(0px)' }}
                  className="flex items-center gap-4"
                >
                  <div className="w-6 h-6 flex items-center justify-center shrink-0">
                    {isLast ? (
                      <Loader2Icon className="w-5 h-5 text-blue-500 animate-spin" />
                    ) : (
                      <CheckCircle2Icon className="w-5 h-5 text-green-500" />
                    )}
                  </div>
                  <span className={`text-sm md:text-base font-medium ${isLast ? 'text-slate-900 dark:text-slate-100' : 'text-slate-500 dark:text-slate-400'}`}>
                    {log.status}
                  </span>
                </motion.div>
              )
            })}
          </AnimatePresence>
        </div>
      </div>
    </div>
  )
}

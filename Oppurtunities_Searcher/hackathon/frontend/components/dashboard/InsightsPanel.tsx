'use client'

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { LightbulbIcon } from 'lucide-react'
import { motion } from 'framer-motion'

export function InsightsPanel({ insights }: { insights: string[] }) {
  return (
    <Card className="h-full bg-slate-50/50 dark:bg-slate-900/50">
      <CardHeader>
        <CardTitle className="text-lg flex items-center gap-2">
          <LightbulbIcon className="w-5 h-5 text-yellow-500" />
          Proactive AI Insights
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        {insights.map((insight, index) => (
          <motion.div 
            key={index}
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: index * 0.1 }}
            className="p-3 bg-white dark:bg-slate-950 border border-slate-100 dark:border-slate-800 rounded-lg shadow-sm"
          >
            <p className="text-sm text-slate-700 dark:text-slate-300">
              {insight}
            </p>
          </motion.div>
        ))}
      </CardContent>
    </Card>
  )
}

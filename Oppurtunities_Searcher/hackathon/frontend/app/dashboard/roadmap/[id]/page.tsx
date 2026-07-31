'use client'

import { use, useEffect, useState } from 'react'
import { notFound } from 'next/navigation'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Skeleton } from '@/components/ui/skeleton'
import { Progress } from '@/components/ui/progress'
import {
  CheckCircle2Icon, CircleIcon, ClockIcon, ChevronLeftIcon,
  ArrowRightIcon, SparklesIcon, AlertCircleIcon, CheckIcon
} from 'lucide-react'
import Link from 'next/link'
import { motion } from 'framer-motion'
import { useQueryClient, useMutation } from '@tanstack/react-query'
import { fetchAiRoadmap, AnalysisResponse, RoadmapResponse } from '@/services/api'

const PRIORITY_COLORS: Record<string, string> = {
  High: 'text-red-600 dark:text-red-400 bg-red-50 dark:bg-red-950/30 border-red-200 dark:border-red-900',
  Medium: 'text-yellow-600 dark:text-yellow-400 bg-yellow-50 dark:bg-yellow-950/30 border-yellow-200 dark:border-yellow-900',
  Low: 'text-green-600 dark:text-green-400 bg-green-50 dark:bg-green-950/30 border-green-200 dark:border-green-900',
}

export default function RoadmapPage({ params }: { params: Promise<{ id: string }> }) {
  const resolvedParams = use(params)
  const queryClient = useQueryClient()
  const cachedData = queryClient.getQueryData<AnalysisResponse>(['ai-analysis'])
  const opp = cachedData?.matches.find(o => o.id === resolvedParams.id)

  const storageKey = `roadmap-progress-${resolvedParams.id}`
  const [completedSteps, setCompletedSteps] = useState<Set<number>>(new Set())

  // Load progress from localStorage
  useEffect(() => {
    try {
      const saved = localStorage.getItem(storageKey)
      if (saved) setCompletedSteps(new Set(JSON.parse(saved)))
    } catch {}
  }, [storageKey])

  const toggleStep = (index: number) => {
    setCompletedSteps(prev => {
      const next = new Set(prev)
      if (next.has(index)) next.delete(index)
      else next.add(index)
      try { localStorage.setItem(storageKey, JSON.stringify([...next])) } catch {}
      return next
    })
  }

  const mutation = useMutation({
    mutationFn: () => {
      if (!cachedData || !opp) throw new Error('Missing cache data')
      return fetchAiRoadmap(cachedData.profile, opp)
    }
  })

  useEffect(() => {
    if (opp && !mutation.data && !mutation.isPending && !mutation.isError) {
      mutation.mutate()
    }
  }, [opp, mutation])

  if (!cachedData || !opp) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50 dark:bg-slate-950">
        <div className="text-center">
          <h2 className="text-xl mb-4">No analysis data found in cache.</h2>
          <Link href="/dashboard"><Button>Run AI Analysis First</Button></Link>
        </div>
      </div>
    )
  }

  if (mutation.isError) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center p-4 bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-50">
        <AlertCircleIcon className="w-12 h-12 text-red-500 mb-4" />
        <h2 className="text-xl font-semibold mb-2">Roadmap Generation Failed</h2>
        <p className="text-slate-500 mb-6 text-center max-w-md">
          {mutation.error instanceof Error ? mutation.error.message : 'Something went wrong.'}
        </p>
        <Button onClick={() => mutation.mutate()}>Try Again</Button>
      </div>
    )
  }

  if (mutation.isPending || !mutation.data) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center p-4 bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-50">
        <SparklesIcon className="w-12 h-12 text-blue-500 animate-pulse mb-4" />
        <h2 className="text-xl font-semibold mb-2">Generating Personalized Roadmap...</h2>
        <p className="text-slate-500 mb-8">Analyzing {opp.title} requirements...</p>
        <div className="space-y-4 w-full max-w-lg">
          {[1,2,3,4,5].map(i => <Skeleton key={i} className="h-24 rounded-xl" />)}
        </div>
      </div>
    )
  }

  const timeline = mutation.data.timeline
  const totalSteps = timeline.length
  const doneCount = completedSteps.size
  const progressPercent = totalSteps > 0 ? Math.round((doneCount / totalSteps) * 100) : 0

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-50">
      <div className="max-w-3xl mx-auto p-4 md:p-8 space-y-8">

        <Link href={`/dashboard/opportunities/${opp.id}`} className="inline-flex items-center text-sm text-slate-500 hover:text-slate-900 dark:hover:text-slate-100 transition-colors">
          <ChevronLeftIcon className="w-4 h-4 mr-1" /> Back to Opportunity
        </Link>

        <div>
          <h1 className="text-3xl font-bold mb-2">Application Roadmap</h1>
          <p className="text-slate-500 text-lg">AI-generated plan for <span className="font-semibold text-slate-700 dark:text-slate-300">{opp.title}</span></p>
        </div>

        {/* Progress Summary Card */}
        <Card className="bg-white dark:bg-slate-900 border-0 shadow-sm">
          <CardContent className="p-6">
            <div className="flex items-center justify-between mb-4">
              <div>
                <p className="text-sm font-medium text-slate-500 mb-1">Overall Progress</p>
                <p className="text-3xl font-bold">{progressPercent}%</p>
                <p className="text-sm text-slate-400">{doneCount} of {totalSteps} steps done</p>
              </div>
              <div className="text-right">
                <p className="text-sm font-medium text-slate-500 mb-1">Final Deadline</p>
                <p className="text-lg font-semibold">{new Date(opp.deadline).toLocaleDateString()}</p>
                <p className="text-sm text-slate-400">{opp.organization}</p>
              </div>
            </div>
            <Progress value={progressPercent} className="h-2.5" />
            {progressPercent === 100 && (
              <p className="text-sm text-green-600 dark:text-green-400 font-semibold mt-3 text-center">
                🎉 All steps complete! Ready to submit.
              </p>
            )}
          </CardContent>
        </Card>

        {/* Timeline */}
        <div className="relative border-l-2 border-slate-200 dark:border-slate-800 ml-4 py-4 space-y-6">
          {timeline.map((step, index) => {
            const isDone = completedSteps.has(index)
            const isActive = !isDone && index === [...Array(totalSteps).keys()].find(i => !completedSteps.has(i))
            const priorityClass = PRIORITY_COLORS[step.priority] || PRIORITY_COLORS['Low']

            return (
              <motion.div
                key={index}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: index * 0.1, type: 'spring' }}
                className="relative pl-8"
              >
                {/* Timeline dot */}
                <div className={`absolute -left-[13px] top-4 rounded-full p-0.5 border-2 ${isDone ? 'bg-green-500 border-green-500 text-white' : isActive ? 'bg-blue-500 border-blue-500 text-white' : 'bg-white dark:bg-slate-950 border-slate-300 dark:border-slate-700 text-slate-400'}`}>
                  {isDone
                    ? <CheckIcon className="w-4 h-4" />
                    : isActive
                      ? <ClockIcon className="w-4 h-4" />
                      : <CircleIcon className="w-4 h-4" />
                  }
                </div>

                <Card className={`transition-all ${isDone ? 'opacity-60 border-green-200 dark:border-green-900' : isActive ? 'border-blue-200 dark:border-blue-800 shadow-md' : 'border-slate-100 dark:border-slate-800 shadow-sm'}`}>
                  <CardHeader className="pb-2">
                    <div className="flex justify-between items-start gap-3">
                      <CardTitle className={`text-base leading-snug ${isDone ? 'line-through text-slate-400' : ''}`}>
                        {step.task}
                      </CardTitle>
                      <div className="flex gap-2 shrink-0">
                        <span className={`text-xs font-medium px-2 py-0.5 rounded border ${priorityClass}`}>
                          {step.priority}
                        </span>
                        <span className="text-xs font-medium text-slate-500 bg-slate-100 dark:bg-slate-800 px-2 py-0.5 rounded">
                          {step.estimated_time}
                        </span>
                      </div>
                    </div>
                  </CardHeader>
                  {step.details && (
                    <CardContent className="pb-3 pt-0">
                      <p className="text-sm text-slate-600 dark:text-slate-400 leading-relaxed bg-slate-50 dark:bg-slate-900 rounded-md p-3 border border-slate-100 dark:border-slate-800">
                        {step.details}
                      </p>
                    </CardContent>
                  )}
                  <CardContent className="pt-0">
                    <Button
                      size="sm"
                      variant={isDone ? 'outline' : isActive ? 'default' : 'outline'}
                      className={`w-full sm:w-auto ${isDone ? 'text-green-600 border-green-300 hover:bg-green-50' : ''}`}
                      onClick={() => toggleStep(index)}
                    >
                      {isDone ? (
                        <><CheckCircle2Icon className="w-4 h-4 mr-2" /> Mark Incomplete</>
                      ) : (
                        <><ArrowRightIcon className="w-4 h-4 mr-2" /> Mark Complete</>
                      )}
                    </Button>
                  </CardContent>
                </Card>
              </motion.div>
            )
          })}
        </div>

      </div>
    </div>
  )
}

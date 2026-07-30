'use client'

import { use, useEffect } from 'react'
import { notFound } from 'next/navigation'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Skeleton } from '@/components/ui/skeleton'
import { CheckCircle2Icon, CircleIcon, ClockIcon, ChevronLeftIcon, ArrowRightIcon, SparklesIcon, AlertCircleIcon } from 'lucide-react'
import Link from 'next/link'
import { motion } from 'framer-motion'
import { useQueryClient, useMutation } from '@tanstack/react-query'
import { fetchAiRoadmap, AnalysisResponse, RoadmapResponse } from '@/services/api'

export default function RoadmapPage({ params }: { params: Promise<{ id: string }> }) {
  const resolvedParams = use(params)
  const queryClient = useQueryClient()
  
  // Read profile and opportunity from cache
  const cachedData = queryClient.getQueryData<AnalysisResponse>(['ai-analysis'])
  const opp = cachedData?.matches.find(o => o.id === resolvedParams.id)

  const mutation = useMutation({
    mutationFn: () => {
      if (!cachedData || !opp) throw new Error("Missing cache data")
      return fetchAiRoadmap(cachedData.profile, opp)
    }
  })

  // Trigger mutation on mount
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
          {mutation.error instanceof Error ? mutation.error.message : "Something went wrong."}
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
        <div className="space-y-4 w-full max-w-md">
          <Skeleton className="h-16 rounded-xl" />
          <Skeleton className="h-16 rounded-xl" />
          <Skeleton className="h-16 rounded-xl" />
        </div>
      </div>
    )
  }

  const timeline = mutation.data.timeline
  const completedSteps = 0
  const progressPercent = 0

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-50">
      <div className="max-w-3xl mx-auto p-4 md:p-8 space-y-8">
        
        <Link href={`/dashboard/opportunities/${opp.id}`} className="inline-flex items-center text-sm text-slate-500 hover:text-slate-900 dark:hover:text-slate-100 transition-colors">
          <ChevronLeftIcon className="w-4 h-4 mr-1" /> Back to Opportunity
        </Link>

        <div>
          <h1 className="text-3xl font-bold mb-2">Application Roadmap</h1>
          <p className="text-slate-500 text-lg">AI-generated plan for {opp.title}</p>
        </div>

        <Card className="bg-white dark:bg-slate-900 border-0 shadow-sm">
          <CardContent className="p-6 flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-slate-500 mb-1">Overall Progress</p>
              <p className="text-3xl font-bold">{progressPercent}%</p>
            </div>
            <div className="text-right">
              <p className="text-sm font-medium text-slate-500 mb-1">Final Deadline</p>
              <p className="text-lg font-semibold">{new Date(opp.deadline).toLocaleDateString()}</p>
            </div>
          </CardContent>
        </Card>

        <div className="relative border-l-2 border-slate-200 dark:border-slate-800 ml-4 py-4 space-y-8">
          {timeline.map((step, index) => {
            const isFirst = index === 0
            
            return (
              <motion.div 
                key={index}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: index * 0.15, type: 'spring' }}
                className="relative pl-8"
              >
                <div className={`absolute -left-[11px] top-1 rounded-full bg-white dark:bg-slate-950 ${isFirst ? 'text-blue-500' : 'text-slate-300'}`}>
                  {isFirst ? <ClockIcon className="w-5 h-5" /> : <CircleIcon className="w-5 h-5" />}
                </div>
                
                <Card className={`transition-colors ${isFirst ? 'border-blue-200 dark:border-blue-900 shadow-md' : 'border-slate-100 dark:border-slate-800 shadow-sm opacity-80'}`}>
                  <CardHeader className="pb-3">
                    <div className="flex justify-between items-start">
                      <CardTitle className="text-lg">{step.task}</CardTitle>
                      <span className="text-xs font-medium text-slate-500 bg-slate-100 dark:bg-slate-800 px-2 py-1 rounded">
                        {step.estimated_time}
                      </span>
                    </div>
                  </CardHeader>
                  <CardContent>
                    <p className="text-slate-600 dark:text-slate-400 text-sm mb-4">
                      Priority: {step.priority}
                    </p>
                    {isFirst && (
                      <Button size="sm" className="w-full sm:w-auto">
                        Start Task <ArrowRightIcon className="w-4 h-4 ml-2" />
                      </Button>
                    )}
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

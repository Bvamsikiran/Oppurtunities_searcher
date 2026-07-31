'use client'

import { use } from 'react'
import { notFound } from 'next/navigation'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Progress } from '@/components/ui/progress'
import { CalendarIcon, BuildingIcon, CheckCircle2Icon, FileTextIcon, SparklesIcon, ChevronLeftIcon, ArrowRightIcon } from 'lucide-react'
import Link from 'next/link'
import { useQueryClient } from '@tanstack/react-query'
import type { AnalysisResponse } from '@/services/api'

export default function OpportunityDetailsPage({ params }: { params: Promise<{ id: string }> }) {
  const resolvedParams = use(params)
  
  // Read directly from the React Query cache
  const queryClient = useQueryClient()
  const cachedData = queryClient.getQueryData<AnalysisResponse>(['ai-analysis'])
  
  if (!cachedData) {
    // If they navigated directly here without hitting the dashboard, they have no cache.
    // In a real app we'd redirect to dashboard or fetch single. For this hackathon:
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50 dark:bg-slate-950">
        <div className="text-center">
          <h2 className="text-xl mb-4">No analysis data found in cache.</h2>
          <Link href="/dashboard"><Button>Run AI Analysis First</Button></Link>
        </div>
      </div>
    )
  }

  const opp = cachedData.matches.find(o => o.id === resolvedParams.id)
  
  if (!opp) {
    notFound()
  }

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-50">
      <div className="max-w-4xl mx-auto p-4 md:p-8 space-y-6">
        
        <Link href="/dashboard" className="inline-flex items-center text-sm text-slate-500 hover:text-slate-900 dark:hover:text-slate-100 transition-colors">
          <ChevronLeftIcon className="w-4 h-4 mr-1" /> Back to Dashboard
        </Link>

        <div className="flex flex-col md:flex-row md:items-start justify-between gap-6">
          <div>
            <div className="flex gap-2 mb-3">
              <Badge variant={opp.priority === 'High' ? 'destructive' : 'secondary'}>{opp.priority} Priority</Badge>
              <Badge variant="outline">{opp.category}</Badge>
            </div>
            <h1 className="text-3xl font-bold mb-2">{opp.title}</h1>
            <div className="flex items-center gap-4 text-slate-500">
              <span className="flex items-center gap-1"><BuildingIcon className="w-4 h-4" /> {opp.organization}</span>
              <span className="flex items-center gap-1"><CalendarIcon className="w-4 h-4" /> Due: {new Date(opp.deadline).toLocaleDateString()}</span>
            </div>
          </div>
          
          <div className="bg-white dark:bg-slate-900 p-4 rounded-xl shadow-sm border border-slate-100 dark:border-slate-800 text-center min-w-[150px]">
            <p className="text-sm font-medium text-slate-500 mb-1">Match Score</p>
            <p className="text-4xl font-black text-green-500">{opp.matchScore ?? opp.match_score}%</p>
          </div>
        </div>

        <Card className="bg-gradient-to-br from-blue-50 to-indigo-50 dark:from-blue-950/20 dark:to-indigo-950/20 border-blue-100 dark:border-blue-900/50">
          <CardHeader className="pb-2">
            <CardTitle className="text-lg flex items-center gap-2 text-blue-700 dark:text-blue-300">
              <SparklesIcon className="w-5 h-5" />
              AI Analysis
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-blue-900 dark:text-blue-100/80 leading-relaxed mb-4">
              {opp.reason}
            </p>
            
            <div className="bg-white/50 dark:bg-blue-950/50 p-4 rounded-lg border border-blue-200/50 dark:border-blue-800/50 mb-4">
              <h4 className="font-semibold text-blue-800 dark:text-blue-200 mb-2 flex items-center gap-2">
                <ArrowRightIcon className="w-4 h-4" /> Recommended Next Step
              </h4>
              <p className="text-sm text-blue-900 dark:text-blue-100/80">{opp.recommended_next_step}</p>
            </div>

            <div className="flex items-center gap-4">
              <div className="flex-1">
                <div className="flex justify-between text-xs mb-1 text-blue-800 dark:text-blue-200">
                  <span>Confidence Level</span>
                  <span>{opp.confidence}%</span>
                </div>
                <Progress value={opp.confidence} className="h-1.5 bg-blue-200 dark:bg-blue-900 [&>div]:bg-blue-600" />
              </div>
              <span className="text-xs font-semibold text-blue-700 dark:text-blue-300 bg-blue-100 dark:bg-blue-900/50 px-2 py-1 rounded">
                {opp.confidence > 80 ? 'High Confidence' : 'Medium Confidence'}
              </span>
            </div>
          </CardContent>
        </Card>

        <div className="grid md:grid-cols-2 gap-6">
          <Card>
            <CardHeader>
              <CardTitle className="text-lg flex items-center gap-2">
                <CheckCircle2Icon className="w-5 h-5 text-slate-500" /> Advantages
              </CardTitle>
            </CardHeader>
            <CardContent>
              <ul className="space-y-3">
                {opp.advantages.map((req, i) => (
                  <li key={i} className="flex items-start gap-2">
                    <div className="mt-1 w-1.5 h-1.5 rounded-full bg-slate-300 shrink-0" />
                    <span className="text-slate-600 dark:text-slate-300 text-sm">{req}</span>
                  </li>
                ))}
              </ul>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="text-lg flex items-center gap-2">
                <FileTextIcon className="w-5 h-5 text-slate-500" /> Missing Skills (To Acquire)
              </CardTitle>
            </CardHeader>
            <CardContent>
              <ul className="space-y-3">
                {opp.missing_skills.length === 0 ? (
                  <p className="text-sm text-slate-500">None identified!</p>
                ) : (
                  opp.missing_skills.map((doc, i) => (
                    <li key={i} className="flex items-start gap-2">
                      <div className="mt-1 w-1.5 h-1.5 rounded-full bg-slate-300 shrink-0" />
                      <span className="text-slate-600 dark:text-slate-300 text-sm">{doc}</span>
                    </li>
                  ))
                )}
              </ul>
            </CardContent>
          </Card>
          
          <Card className="md:col-span-2">
            <CardHeader>
              <CardTitle className="text-lg flex items-center gap-2">
                <BuildingIcon className="w-5 h-5 text-slate-500" /> Source Details
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid md:grid-cols-2 gap-4 text-sm">
                <div>
                  <span className="text-slate-500 block mb-1">Provider</span>
                  <span className="font-medium">{opp.provider || 'Internal'}</span>
                </div>
                <div>
                  <span className="text-slate-500 block mb-1">Source</span>
                  <span className="font-medium truncate block" title={opp.source}>{opp.source || 'Offline'}</span>
                </div>
                {opp.url && (
                  <div className="md:col-span-2 mt-4 pt-4 border-t border-slate-100 dark:border-slate-800">
                    <span className="text-slate-500 block mb-2">Original Apply Link</span>
                    <a href={opp.url} target="_blank" rel="noopener noreferrer" className="text-blue-600 dark:text-blue-400 hover:underline inline-flex items-center gap-1 font-medium bg-blue-50 dark:bg-blue-900/30 px-3 py-2 rounded-md">
                      Go to Application <ArrowRightIcon className="w-4 h-4" />
                    </a>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>
        </div>

        <div className="pt-6 pb-12 flex justify-center">
          <Link href={`/dashboard/roadmap/${opp.id}`}>
            <Button size="lg" className="rounded-full shadow-lg hover:shadow-xl transition-all hover:-translate-y-1">
              <SparklesIcon className="w-5 h-5 mr-2" />
              Generate Application Roadmap
            </Button>
          </Link>
        </div>

      </div>
    </div>
  )
}

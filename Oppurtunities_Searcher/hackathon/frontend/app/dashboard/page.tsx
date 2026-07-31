'use client'

import { useState, useEffect, useRef } from 'react'
import { DashboardHero } from '@/components/dashboard/DashboardHero'
import { OpportunityCard } from '@/components/dashboard/OpportunityCard'
import { InsightsPanel } from '@/components/dashboard/InsightsPanel'
import { LiveProgress } from '@/components/dashboard/LiveProgress'
import { ProfileInput } from '@/components/dashboard/ProfileInput'
import { Button } from '@/components/ui/button'
import { AlertCircleIcon, PlusIcon } from 'lucide-react'
import { streamAiDiscovery, AnalysisResponse } from '@/services/api'
import { useQueryClient } from '@tanstack/react-query'
import { ChatBot } from '@/components/ChatBot'

type DashboardState = 'input' | 'discovering' | 'results' | 'error'

export default function DashboardPage() {
  const queryClient = useQueryClient()
  const [appState, setAppState] = useState<DashboardState>('input')
  const [errorMsg, setErrorMsg] = useState('')
  const [logs, setLogs] = useState<{status: string, timestamp: number}[]>([])
  const [finalData, setFinalData] = useState<AnalysisResponse | null>(null)
  const abortRef = useRef<AbortController | null>(null)

  // Restore state from cache if navigating back from a details page
  useEffect(() => {
    const cachedData = queryClient.getQueryData<AnalysisResponse>(['ai-analysis'])
    if (cachedData && appState === 'input') {
      setFinalData(cachedData)
      setAppState('results')
    }
  }, [queryClient, appState])

  const handleStartDiscovery = async (userProfile: string) => {
    setAppState('discovering')
    setLogs([])
    setErrorMsg('')
    setFinalData(null)
    abortRef.current = new AbortController()
    
    try {
      await streamAiDiscovery(userProfile, (type, message, data) => {
        if (type === 'progress') {
          setLogs(prev => [...prev, { status: message, timestamp: Date.now() }])
        } else if (type === 'complete') {
          setFinalData(data)
          queryClient.setQueryData(['ai-analysis'], data)
          setTimeout(() => setAppState('results'), 1500) // Brief pause to show completion checkmark
        } else if (type === 'error') {
          setErrorMsg(message)
          setAppState('error')
        }
      })
    } catch (err: any) {
      if (err.name === 'AbortError') return // user cancelled
      setErrorMsg(err.message || "Failed to connect to Discovery Service")
      setAppState('error')
    }
  }

  const handleCancel = () => {
    abortRef.current?.abort()
    setAppState('input')
  }

  if (appState === 'input') {
    return (
      <div className="min-h-screen bg-slate-50 dark:bg-slate-950 p-4 md:p-8 flex items-center justify-center">
        <ProfileInput onSubmit={handleStartDiscovery} />
      </div>
    )
  }

  if (appState === 'discovering') {
    return (
      <div className="min-h-screen bg-slate-50 dark:bg-slate-950 p-4 md:p-8 flex items-center justify-center">
        <LiveProgress 
          currentStatus={logs[logs.length - 1]?.status || 'Initializing...'} 
          logs={logs}
          onCancel={handleCancel}
        />
      </div>
    )
  }

  if (appState === 'error') {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center p-4 bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-50">
        <AlertCircleIcon className="w-12 h-12 text-red-500 mb-4" />
        <h2 className="text-xl font-semibold mb-2">Discovery Failed</h2>
        <p className="text-slate-500 mb-6 text-center max-w-md">
          {errorMsg}
        </p>
        <Button onClick={() => setAppState('input')}>Back to Profile</Button>
      </div>
    )
  }

  if (appState === 'results' && finalData) {
    return (
      <div className="min-h-screen bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-50">
        <div className="max-w-7xl mx-auto p-4 md:p-8">
          
          <div className="flex justify-end mb-6 gap-2">
            <Button variant="outline" onClick={() => setAppState('input')}>Update Profile</Button>
            <Button onClick={() => setAppState('input')}><PlusIcon className="w-4 h-4 mr-2" /> Find New Opportunities</Button>
          </div>

          <DashboardHero profile={finalData.profile} insightsCount={finalData.insights.length} />

          <div className="grid lg:grid-cols-3 gap-8">
            <div className="lg:col-span-2 space-y-6">
              <div className="flex items-center justify-between">
                <h2 className="text-xl font-semibold">Recommended for you</h2>
                <Button variant="link" className="text-sm text-blue-600 dark:text-blue-400">View all</Button>
              </div>
              
              <div className="grid sm:grid-cols-2 gap-4">
                {finalData.matches.length > 0 ? (
                  finalData.matches.map(opp => (
                    <OpportunityCard key={opp.id} opportunity={opp} />
                  ))
                ) : (
                  <div className="col-span-full bg-slate-100 dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-12 text-center flex flex-col items-center justify-center">
                    <div className="w-16 h-16 bg-slate-200 dark:bg-slate-800 rounded-full flex items-center justify-center mb-4">
                      <PlusIcon className="w-8 h-8 text-slate-400" />
                    </div>
                    <h3 className="text-xl font-semibold mb-2">No Matches Found</h3>
                    <p className="text-slate-500 mb-6 max-w-sm">We couldn't find any opportunities matching your current profile. Try expanding your skills or updating your bio.</p>
                    <Button onClick={() => setAppState('input')}>Update Profile</Button>
                  </div>
                )}
              </div>
            </div>

            <div className="space-y-8">
              <InsightsPanel insights={finalData.insights} />
            </div>
          </div>
        </div>
        <ChatBot analysisData={finalData} />
      </div>
    )
  }

  return null
}

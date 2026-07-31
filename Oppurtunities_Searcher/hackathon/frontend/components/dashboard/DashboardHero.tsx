'use client'

import { Card, CardContent } from '@/components/ui/card'
import { Progress } from '@/components/ui/progress'
import { SparklesIcon, TargetIcon, ZapIcon } from 'lucide-react'
import type { ProfileOutput } from '@/services/api'

export function DashboardHero({ profile, insightsCount }: { profile: ProfileOutput, insightsCount: number }) {
  return (
    <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4 mb-8">
      <Card className="col-span-full bg-gradient-to-br from-slate-900 to-slate-800 text-white border-0 shadow-lg relative overflow-hidden">
        <div className="absolute top-0 right-0 p-8 opacity-10">
          <SparklesIcon className="w-32 h-32" />
        </div>
        <CardContent className="p-6 md:p-8 flex flex-col justify-center h-full relative z-10">
          <h2 className="text-3xl font-bold mb-2">Welcome back</h2>
          <p className="text-slate-300 text-lg max-w-xl line-clamp-2">
            {profile.summary}
          </p>
        </CardContent>
      </Card>

      <Card>
        <CardContent className="p-6 flex items-center space-x-4">
          <div className="p-3 bg-blue-100 dark:bg-blue-900/30 rounded-full">
            <ZapIcon className="w-6 h-6 text-blue-600 dark:text-blue-400" />
          </div>
          <div className="flex-1">
            <p className="text-sm font-medium text-slate-500">Profile Score</p>
            <div className="flex items-baseline space-x-2">
              <h3 className="text-2xl font-bold">{profile.profile_score}</h3>
              <span className="text-sm text-slate-500">/ 100</span>
            </div>
            <Progress value={profile.profile_score} className="h-1.5 mt-2" />
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardContent className="p-6 flex items-center space-x-4">
          <div className="p-3 bg-green-100 dark:bg-green-900/30 rounded-full">
            <TargetIcon className="w-6 h-6 text-green-600 dark:text-green-400" />
          </div>
          <div className="flex-1">
            <p className="text-sm font-medium text-slate-500">Profile Strength</p>
            <div className="flex items-baseline space-x-2">
              <h3 className="text-2xl font-bold">{profile.profile_score}%</h3>
            </div>
            <Progress value={profile.profile_score} className="h-1.5 mt-2 bg-slate-100 [&>div]:bg-green-500" />
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardContent className="p-6 flex items-center space-x-4">
          <div className="p-3 bg-purple-100 dark:bg-purple-900/30 rounded-full">
            <SparklesIcon className="w-6 h-6 text-purple-600 dark:text-purple-400" />
          </div>
          <div className="flex-1">
            <p className="text-sm font-medium text-slate-500">New Insights</p>
            <h3 className="text-2xl font-bold">{insightsCount}</h3>
            <p className="text-xs text-slate-400 mt-1">Generated specifically for you</p>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

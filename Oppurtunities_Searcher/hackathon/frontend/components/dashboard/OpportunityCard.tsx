'use client'

import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Progress } from '@/components/ui/progress'
import { CalendarIcon, BriefcaseIcon, CheckCircle2Icon } from 'lucide-react'
import { motion } from 'framer-motion'
import Link from 'next/link'
import type { MatchingOutput } from '@/services/api'

export function OpportunityCard({ opportunity }: { opportunity: MatchingOutput }) {
  const isHighPriority = opportunity.priority === 'High'
  
  return (
    <motion.div whileHover={{ y: -4 }} transition={{ type: 'spring', stiffness: 300 }}>
      <Card className="h-full flex flex-col hover:border-slate-400 dark:hover:border-slate-600 transition-colors">
        <CardHeader className="pb-3">
          <div className="flex justify-between items-start mb-2">
            <div className="flex gap-2">
              <Badge variant={isHighPriority ? 'destructive' : 'secondary'}>
                {opportunity.priority || 'Normal'} Priority
              </Badge>
              {opportunity.provider && (
                <Badge variant="outline" className="text-xs bg-slate-100 dark:bg-slate-800">
                  {opportunity.provider}
                </Badge>
              )}
            </div>
            <Badge variant="outline" className="text-xs">
              {opportunity.category || opportunity.type}
            </Badge>
          </div>
          <CardTitle className="line-clamp-1">{opportunity.title}</CardTitle>
          <CardDescription className="flex items-center gap-1 text-sm">
            <BriefcaseIcon className="w-3 h-3" />
            {opportunity.organization}
          </CardDescription>
        </CardHeader>
        
        <CardContent className="flex-grow pb-4">
          <div className="space-y-4">
            <div className="space-y-1">
              <div className="flex justify-between text-sm">
                <span className="text-slate-500 font-medium">Match Score</span>
                <span className="font-bold text-green-600 dark:text-green-400">{opportunity.match_score ?? (opportunity as any).matchScore ?? (opportunity as any).hybrid_score ?? 0}%</span>
              </div>
              <Progress value={opportunity.match_score ?? (opportunity as any).matchScore ?? (opportunity as any).hybrid_score ?? 0} className="h-2" />
            </div>

            <div className="space-y-1">
              <div className="flex justify-between text-sm">
                <span className="text-slate-500 font-medium">AI Confidence</span>
                <span className="font-semibold">{opportunity.confidence ?? (opportunity as any).ai_confidence ?? 0}%</span>
              </div>
            </div>

            {opportunity.probability && (
              <div className="grid grid-cols-2 gap-4 pt-4 border-t border-slate-100 dark:border-slate-800">
                <div className="space-y-1">
                  <span className="text-xs text-slate-500 uppercase font-semibold">Probability</span>
                  <div className="text-sm font-medium">{opportunity.probability}</div>
                </div>
                <div className="space-y-1">
                  <span className="text-xs text-slate-500 uppercase font-semibold">Difficulty</span>
                  <div className="text-sm font-medium">{opportunity.difficulty}</div>
                </div>
                <div className="space-y-1 col-span-2">
                  <span className="text-xs text-slate-500 uppercase font-semibold">Time Estimate</span>
                  <div className="text-sm font-medium">{opportunity.time_estimate}</div>
                </div>
              </div>
            )}
            
            {opportunity.action_items && opportunity.action_items.length > 0 && (
              <div className="pt-4 border-t border-slate-100 dark:border-slate-800 space-y-2">
                <span className="text-xs text-slate-500 uppercase font-semibold">Action Items</span>
                <ul className="text-sm space-y-1 list-disc list-inside text-slate-700 dark:text-slate-300">
                  {opportunity.action_items.map((action, i) => (
                    <li key={i}>{action}</li>
                  ))}
                </ul>
              </div>
            )}

            <div className="bg-slate-50 dark:bg-slate-900 p-3 rounded-md text-sm border border-slate-100 dark:border-slate-800">
              <p className="flex items-start gap-2">
                <CheckCircle2Icon className="w-4 h-4 text-blue-500 mt-0.5 shrink-0" />
                <span className="text-slate-600 dark:text-slate-300 line-clamp-2">
                  {opportunity.reason}
                </span>
              </p>
            </div>
          </div>
        </CardContent>

        <CardFooter className="pt-0 flex items-center justify-between">
          <div className="flex items-center text-xs text-slate-500">
            <CalendarIcon className="w-3 h-3 mr-1" />
            {new Date(opportunity.deadline).toLocaleDateString()}
          </div>
          <Link href={`/dashboard/opportunities/${opportunity.id}`}>
            <Button size="sm" variant="outline" className="text-xs">
              View Details
            </Button>
          </Link>
        </CardFooter>
      </Card>
    </motion.div>
  )
}

'use client'

import { useState } from 'react'
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Progress } from '@/components/ui/progress'
import { CalendarIcon, BriefcaseIcon, CheckCircle2Icon, BanknoteIcon, AwardIcon, TrendingUpIcon, StarIcon, ChevronDownIcon, ChevronUpIcon, AlertTriangleIcon, CheckCircleIcon } from 'lucide-react'
import { motion, AnimatePresence } from 'framer-motion'
import Link from 'next/link'
import type { MatchingOutput } from '@/services/api'

const getRewardIcon = (type: string) => {
  switch (type.toLowerCase()) {
    case 'money': return <BanknoteIcon className="w-3 h-3 mr-1" />
    case 'certificate': return <AwardIcon className="w-3 h-3 mr-1" />
    case 'experience': return <TrendingUpIcon className="w-3 h-3 mr-1" />
    default: return <StarIcon className="w-3 h-3 mr-1" />
  }
}

const getEffortColor = (effort?: string) => {
  switch (effort) {
    case 'low': return 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-300 border-green-200 dark:border-green-800'
    case 'medium': return 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-300 border-yellow-200 dark:border-yellow-800'
    case 'high': return 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-300 border-red-200 dark:border-red-800'
    default: return 'bg-slate-100 text-slate-800 dark:bg-slate-800 dark:text-slate-300'
  }
}

export function OpportunityCard({ opportunity }: { opportunity: MatchingOutput }) {
  const isHighPriority = opportunity.priority === 'High'
  const [showFallback, setShowFallback] = useState(false)
  
  return (
    <motion.div whileHover={{ y: -4 }} transition={{ type: 'spring', stiffness: 300 }} className="h-full">
      <Card className="h-full flex flex-col hover:border-slate-400 dark:hover:border-slate-600 transition-colors">
        <CardHeader className="pb-3">
          <div className="flex justify-between items-start mb-2 flex-wrap gap-2">
            <div className="flex flex-wrap gap-2">
              <Badge variant={isHighPriority ? 'destructive' : 'secondary'}>
                {opportunity.priority || 'Normal'} Priority
              </Badge>
              {opportunity.effort_level && (
                <Badge variant="outline" className={`text-xs capitalize ${getEffortColor(opportunity.effort_level)}`}>
                  {opportunity.effort_level} Effort
                </Badge>
              )}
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
            
            {/* Risk / Reward Score or Match Score */}
            <div className="space-y-1">
              <div className="flex justify-between text-sm">
                <span className="text-slate-500 font-medium">
                  {opportunity.risk_reward_score !== undefined ? 'Risk-Reward Score' : 'Match Score'}
                </span>
                <span className="font-bold text-blue-600 dark:text-blue-400">
                  {opportunity.risk_reward_score ?? opportunity.match_score ?? (opportunity as any).hybrid_score ?? 0}%
                </span>
              </div>
              <Progress value={opportunity.risk_reward_score ?? opportunity.match_score ?? (opportunity as any).hybrid_score ?? 0} className="h-2" />
            </div>

            {/* Rewards & Stipend */}
            {(opportunity.reward_types || opportunity.stipend_amount) && (
              <div className="flex flex-wrap gap-2">
                {opportunity.reward_types?.map((reward) => (
                  <Badge key={reward} variant="outline" className="text-xs capitalize bg-blue-50 text-blue-700 dark:bg-blue-950 dark:text-blue-300 border-blue-200 dark:border-blue-800">
                    {getRewardIcon(reward)} {reward.replace('_', ' ')}
                  </Badge>
                ))}
                {opportunity.stipend_amount && opportunity.stipend_amount.toLowerCase() !== 'none' && (
                  <Badge variant="outline" className="text-xs bg-emerald-50 text-emerald-700 dark:bg-emerald-950 dark:text-emerald-300 border-emerald-200 dark:border-emerald-800">
                    <BanknoteIcon className="w-3 h-3 mr-1" /> {opportunity.stipend_amount}
                  </Badge>
                )}
              </div>
            )}

            {/* Why Low Risk / High Reward */}
            {opportunity.why_low_risk && (
              <div className="bg-slate-50 dark:bg-slate-900 p-3 rounded-md text-sm border border-slate-100 dark:border-slate-800 space-y-2">
                <p className="flex items-start gap-2">
                  <CheckCircle2Icon className="w-4 h-4 text-green-500 mt-0.5 shrink-0" />
                  <span className="text-slate-600 dark:text-slate-300 line-clamp-2">
                    {opportunity.why_low_risk}
                  </span>
                </p>
                {opportunity.why_high_reward && (
                  <p className="flex items-start gap-2">
                    <TrendingUpIcon className="w-4 h-4 text-blue-500 mt-0.5 shrink-0" />
                    <span className="text-slate-600 dark:text-slate-300 line-clamp-2">
                      {opportunity.why_high_reward}
                    </span>
                  </p>
                )}
              </div>
            )}

            {!opportunity.why_low_risk && (
              <div className="bg-slate-50 dark:bg-slate-900 p-3 rounded-md text-sm border border-slate-100 dark:border-slate-800">
                <p className="flex items-start gap-2">
                  <CheckCircle2Icon className="w-4 h-4 text-blue-500 mt-0.5 shrink-0" />
                  <span className="text-slate-600 dark:text-slate-300 line-clamp-2">
                    {opportunity.reason}
                  </span>
                </p>
              </div>
            )}

            {/* Endorsements */}
            {opportunity.endorsements && opportunity.endorsements.length > 0 && (
              <div className="space-y-2 pt-2 border-t border-slate-100 dark:border-slate-800">
                <span className="text-xs text-slate-500 uppercase font-semibold">Peer Endorsements</span>
                {opportunity.endorsements.map((end, idx) => (
                  <div key={idx} className="text-xs bg-slate-50 dark:bg-slate-900 p-2 rounded border border-slate-100 dark:border-slate-800 flex flex-col gap-1">
                    <div className="flex items-center gap-1 font-semibold text-slate-700 dark:text-slate-300">
                      {end.author}
                      {end.verified_badge && <CheckCircleIcon className="w-3 h-3 text-blue-500" />}
                    </div>
                    <div className="text-slate-600 dark:text-slate-400 italic">"{end.comment}"</div>
                  </div>
                ))}
              </div>
            )}

            {/* Fallback Guidance Accordion */}
            {opportunity.fallback_guidance && (
              <div className="pt-2 border-t border-slate-100 dark:border-slate-800">
                <button 
                  onClick={() => setShowFallback(!showFallback)}
                  className="w-full flex items-center justify-between text-xs font-semibold text-slate-600 dark:text-slate-300 hover:text-blue-600 dark:hover:text-blue-400 transition-colors"
                >
                  <span className="flex items-center gap-1">
                    <AlertTriangleIcon className="w-3 h-3" />
                    10-Min Fallback Plan
                  </span>
                  {showFallback ? <ChevronUpIcon className="w-4 h-4" /> : <ChevronDownIcon className="w-4 h-4" />}
                </button>
                <AnimatePresence>
                  {showFallback && (
                    <motion.div 
                      initial={{ height: 0, opacity: 0 }}
                      animate={{ height: 'auto', opacity: 1 }}
                      exit={{ height: 0, opacity: 0 }}
                      className="overflow-hidden"
                    >
                      <div className="mt-3 space-y-3 text-xs bg-orange-50 dark:bg-orange-950/30 text-orange-800 dark:text-orange-200 p-3 rounded border border-orange-100 dark:border-orange-900">
                        <div>
                          <strong className="block mb-1">Takeaway if applied:</strong>
                          {opportunity.fallback_guidance.key_takeaway}
                        </div>
                        <div>
                          <strong className="block mb-1">Worst-case learning:</strong>
                          {opportunity.fallback_guidance.worst_case_learning}
                        </div>
                        <div>
                          <strong className="block mb-1">Action steps (10 mins):</strong>
                          <ul className="list-decimal list-inside space-y-1">
                            {opportunity.fallback_guidance.ten_minute_plan.map((step, idx) => (
                              <li key={idx}>{step}</li>
                            ))}
                          </ul>
                        </div>
                      </div>
                    </motion.div>
                  )}
                </AnimatePresence>
              </div>
            )}

          </div>
        </CardContent>

        <CardFooter className="pt-0 flex items-center justify-between mt-auto">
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

import { useState } from 'react'
import { Button } from '@/components/ui/button'
import { Textarea } from '@/components/ui/textarea'
import { SparklesIcon } from 'lucide-react'

export interface ProfileInputProps {
  onSubmit: (profileData: string) => void
  initialData?: string
}

export function ProfileInput({ onSubmit, initialData = '' }: ProfileInputProps) {
  const [data, setData] = useState(initialData)

  return (
    <div className="w-full max-w-2xl mx-auto mt-12 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-6 md:p-8 shadow-sm">
      <div className="flex items-center gap-3 mb-6">
        <div className="p-2 bg-blue-100 dark:bg-blue-900/30 rounded-lg">
          <SparklesIcon className="w-5 h-5 text-blue-600 dark:text-blue-400" />
        </div>
        <div>
          <h2 className="text-xl font-semibold">Your Profile</h2>
          <p className="text-sm text-slate-500">Paste your resume, LinkedIn summary, or describe yourself.</p>
        </div>
      </div>
      
      <Textarea 
        className="min-h-[250px] resize-y mb-6 font-mono text-sm"
        placeholder="E.g. I am a junior computer science student at Stanford looking for a summer 2027 software engineering internship. I know React, Python, and Go..."
        value={data}
        onChange={(e) => setData(e.target.value)}
        onKeyDown={(e) => {
          if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault()
            if (data.trim()) {
              onSubmit(data)
            }
          }
        }}
      />
      
      <div className="flex justify-end">
        <Button 
          onClick={() => onSubmit(data)}
          disabled={!data.trim()}
          className="w-full md:w-auto"
        >
          Find Opportunities
        </Button>
      </div>
    </div>
  )
}

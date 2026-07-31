'use client'

import { motion } from 'framer-motion'
import { ArrowRight, Sparkles, Target, Zap } from 'lucide-react'
import Link from 'next/link'
import { useRouter } from 'next/navigation'
import { useState } from 'react'

export default function Home() {
  const router = useRouter()
  const [profile, setProfile] = useState('')

  const handleAnalyze = (e: React.FormEvent) => {
    e.preventDefault()
    // For the hackathon demo, we'll store this in localStorage or just navigate
    // to the dashboard which currently uses dbUserInput for the demo.
    if (profile.trim()) {
      localStorage.setItem('userProfile', profile)
    }
    router.push('/dashboard')
  }

  return (
    <div className="min-h-screen bg-black text-slate-50 flex flex-col items-center justify-center relative overflow-hidden font-sans">
      
      {/* Dynamic Background */}
      <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_center,_var(--tw-gradient-stops))] from-blue-900/20 via-black to-black -z-10" />
      <div className="absolute top-0 w-full h-[500px] bg-gradient-to-b from-blue-600/10 to-transparent -z-10" />

      <main className="flex flex-col items-center justify-center w-full max-w-5xl px-6 py-20 z-10 text-center">
        
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="flex items-center gap-2 px-4 py-2 rounded-full bg-blue-950/30 border border-blue-900/50 text-blue-400 mb-8"
        >
          <Sparkles className="w-4 h-4" />
          <span className="text-sm font-medium tracking-wide">AI-Powered Career Intelligence</span>
        </motion.div>

        <motion.h1
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.1 }}
          className="text-5xl md:text-7xl font-bold tracking-tight mb-6 bg-clip-text text-transparent bg-gradient-to-r from-white to-slate-400"
        >
          Stop Searching.<br/>Start <span className="text-blue-500">Matching.</span>
        </motion.h1>

        <motion.p
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.2 }}
          className="text-lg md:text-xl text-slate-400 max-w-2xl mb-12"
        >
          Paste your background, skills, or resume. Our AI will instantly analyze your profile against top opportunities and generate a personalized roadmap to land them.
        </motion.p>

        <motion.form 
          onSubmit={handleAnalyze}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.3 }}
          className="w-full max-w-2xl bg-slate-900/50 backdrop-blur-xl border border-slate-800 rounded-2xl p-2 md:p-3 flex flex-col md:flex-row gap-3 shadow-2xl"
        >
          <textarea 
            value={profile}
            onChange={(e) => setProfile(e.target.value)}
            placeholder="I am a CS junior with experience in Python and React. Looking for summer internships in AI..."
            className="flex-1 bg-transparent resize-none outline-none text-slate-200 placeholder:text-slate-600 p-4 h-32 md:h-auto min-h-[60px] text-base"
          />
          <button 
            type="submit"
            className="bg-blue-600 hover:bg-blue-500 text-white px-8 py-4 md:py-0 rounded-xl font-semibold transition-all duration-300 flex items-center justify-center gap-2 group whitespace-nowrap"
          >
            Analyze Profile
            <ArrowRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
          </button>
        </motion.form>

        {/* Feature Highlights */}
        <motion.div 
          initial={{ opacity: 0, y: 40 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7, delay: 0.5 }}
          className="grid md:grid-cols-3 gap-8 mt-24 text-left max-w-4xl"
        >
          <div className="flex flex-col gap-3">
            <div className="w-12 h-12 rounded-full bg-blue-900/30 flex items-center justify-center text-blue-400 border border-blue-800/50">
              <Zap className="w-6 h-6" />
            </div>
            <h3 className="text-xl font-semibold text-slate-200">Instant Analysis</h3>
            <p className="text-slate-500 text-sm">Our AI breaks down your strengths, weaknesses, and identifies your optimal domains in seconds.</p>
          </div>
          <div className="flex flex-col gap-3">
            <div className="w-12 h-12 rounded-full bg-purple-900/30 flex items-center justify-center text-purple-400 border border-purple-800/50">
              <Target className="w-6 h-6" />
            </div>
            <h3 className="text-xl font-semibold text-slate-200">Smart Matching</h3>
            <p className="text-slate-500 text-sm">We score you against real opportunities, telling you exactly why you match and what you're missing.</p>
          </div>
          <div className="flex flex-col gap-3">
            <div className="w-12 h-12 rounded-full bg-emerald-900/30 flex items-center justify-center text-emerald-400 border border-emerald-800/50">
              <Sparkles className="w-6 h-6" />
            </div>
            <h3 className="text-xl font-semibold text-slate-200">Actionable Roadmaps</h3>
            <p className="text-slate-500 text-sm">Don't just get rejected. Get a step-by-step timeline on how to build the missing skills to land the role.</p>
          </div>
        </motion.div>

      </main>
    </div>
  )
}

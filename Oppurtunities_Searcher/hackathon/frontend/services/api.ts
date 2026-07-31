export interface ProfileOutput {
  summary: string;
  strengths: string[];
  weaknesses: string[];
  recommended_domains: string[];
  profile_score: number;
}

export interface MatchingOutput {
  id: string; // original id
  title: string;
  organization: string;
  category: string;
  deadline: string;
  priority: 'High' | 'Medium' | 'Low';
  provider?: string;
  type?: string;
  source?: string;
  url?: string;
  location?: string;
  description?: string;
  
  // AI generated fields
  match_score: number;
  confidence: number;
  reason: string;
  missing_skills: string[];
  advantages: string[];
  recommended_next_step: string;
  probability: string;
  difficulty: string;
  time_estimate: string;
  action_items: string[];
  hybrid_score: number;
  
  // Risk-Reward and Fallback fields
  risk_reward_score?: number;
  effort_level?: 'low' | 'medium' | 'high';
  reward_types?: string[];
  stipend_amount?: string;
  why_low_risk?: string;
  why_high_reward?: string;
  fallback_guidance?: {
    key_takeaway: string;
    worst_case_learning: string;
    ten_minute_plan: string[];
  };
  endorsements?: {
    author: string;
    comment: string;
    verified_badge: boolean;
  }[];
}

export interface AnalysisResponse {
  profile: ProfileOutput;
  matches: MatchingOutput[];
  insights: string[];
}

export interface RoadmapStep {
  task: string;
  priority: string;
  estimated_time: string;
  details?: string;
}

export interface RoadmapResponse {
  timeline: RoadmapStep[];
}

import { createClient } from '@/utils/supabase/client'

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function getAuthHeader() {
  const supabase = createClient()
  const { data } = await supabase.auth.getSession()
  const token = data.session?.access_token
  
  // For local hackathon demo, bypass auth if not logged in
  const MOCK_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0X3VzZXIifQ.WO7paF7Y6QtDXVQbUPHxy32AMUw08QHmB8J8NNrpxes";
  const finalToken = token || MOCK_TOKEN;

  return { 'Authorization': `Bearer ${finalToken}` }
}



export async function streamAiDiscovery(
  userInput: string,
  onEvent: (type: string, message: string, data?: any) => void
): Promise<void> {
  const authHeader = await getAuthHeader();
  
  const response = await fetch(`${API_BASE}/ai/discover`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...authHeader },
    body: JSON.stringify({ user_input: userInput }),
    credentials: 'omit'
  });

  if (!response.ok) {
    throw new Error(`Discovery failed: ${response.statusText}`);
  }

  const reader = response.body?.getReader();
  if (!reader) throw new Error('No readable stream available');

  const decoder = new TextDecoder();
  let buffer = '';

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });
    
    // Process SSE lines
    const lines = buffer.split('\n\n');
    buffer = lines.pop() || ''; // Keep the incomplete line in the buffer

    for (const line of lines) {
      if (line.startsWith('data: ')) {
        try {
          const jsonStr = line.substring(6);
          const payload = JSON.parse(jsonStr);
          onEvent(payload.type, payload.message, payload.data);
        } catch (e) {
          console.error('Failed to parse SSE line:', line);
        }
      }
    }
  }
}

export async function fetchAiRoadmap(userProfile: any, opportunity: any): Promise<RoadmapResponse> {
  const authHeader = await getAuthHeader()
  const res = await fetch(`${API_BASE}/ai/roadmap`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...authHeader },
    body: JSON.stringify({ user_profile: userProfile, opportunity }),
    credentials: 'omit'
  });

  if (!res.ok) {
    throw new Error(`Roadmap generation failed: ${res.statusText}`);
  }
  
  return res.json();
}

export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
}

export async function chatWithAI(
  messages: ChatMessage[],
  context: { profile_summary?: string; top_opportunities?: any[] }
): Promise<string> {
  const authHeader = await getAuthHeader();
  const res = await fetch(`${API_BASE}/ai/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...authHeader },
    body: JSON.stringify({ messages, context }),
    credentials: 'omit'
  });
  if (!res.ok) throw new Error(`Chat failed: ${res.statusText}`);
  const data = await res.json();
  return data.reply;
}

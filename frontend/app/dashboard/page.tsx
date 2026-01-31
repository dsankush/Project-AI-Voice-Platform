'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import LayoutWrapper from '@/components/LayoutWrapper';
import { GlassCard } from '@/components/ui/GlassCard';
import { StatusDot } from '@/components/ui/StatusDot';
import { agentsAPI } from '@/lib/api/agents';
import { callsAPI } from '@/lib/api/calls';
import { Phone, Clock, DollarSign, TrendingUp, Bot, PhoneCall } from 'lucide-react';
import { CardSkeleton, PageLoadingSkeleton } from '@/components/ui/LoadingSkeleton';
export default function DashboardPage() {
  const router = useRouter();
  const [stats, setStats] = useState({
    totalAgents: 0,
    totalCalls: 0,
    totalDuration: 0,
    totalCost: 0
  });
  const [agents, setAgents] = useState<any[]>([]);
  const [calls, setCalls] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      // Load agents
      const agentsRes = await agentsAPI.list(1, 5);
      setAgents(agentsRes.agents || []);
      
      // Load recent calls
      const callsRes = await callsAPI.list(1, 5);
      setCalls(callsRes.calls || []);
      
      // Calculate stats
      const totalAgents = agentsRes.total || 0;
      const totalCalls = callsRes.total || 0;
      const totalDuration = (callsRes.calls || []).reduce((sum: number, call: any) => sum + (call.duration_seconds || 0), 0);
      const totalCost = (callsRes.calls || []).reduce((sum: number, call: any) => sum + (call.cost || 0), 0);
      
      setStats({ totalAgents, totalCalls, totalDuration, totalCost });
    } catch (error) {
      console.error('Failed to load dashboard:', error);
    } finally {
      setLoading(false);
    }
  };

  const formatDuration = (seconds: number) => {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    return hours > 0 ? `${hours}h ${minutes}m` : `${minutes}m`;
  };

  if (loading) {
    return (
      <LayoutWrapper>
        <PageLoadingSkeleton />
        <div className="flex items-center justify-center h-full">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500"></div>
        </div>
      </LayoutWrapper>
    );
  }

  return (
    <LayoutWrapper>
      <div className="space-y-6">
        {/* Header */}
        <div>
          <h1 className="text-3xl font-semibold text-white mb-2">Dashboard</h1>
          <p className="text-gray-400">Welcome back! Here's your platform overview.</p>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {/* Total Agents */}
          <GlassCard hover>
            <div className="flex items-start justify-between">
              <div className="flex-1">
                <p className="text-xs font-medium text-[#71717A] uppercase tracking-wider mb-2">Total Agents</p>
                <p className="text-3xl font-semibold text-[#FAFAFA]">{stats.totalAgents}</p>
              </div>
              <div className="w-10 h-10 bg-blue-500/10 rounded-lg flex items-center justify-center">
                <Bot className="w-5 h-5 text-blue-400" />
              </div>
            </div>
          </GlassCard>

          {/* Total Calls */}
          <GlassCard hover>
            <div className="flex items-start justify-between">
              <div className="flex-1">
                <p className="text-xs font-medium text-[#71717A] uppercase tracking-wider mb-2">Total Calls</p>
                <p className="text-3xl font-semibold text-[#FAFAFA]">{stats.totalCalls}</p>
              </div>
              <div className="w-10 h-10 bg-green-500/10 rounded-lg flex items-center justify-center">
                <Phone className="w-5 h-5 text-green-400" />
              </div>
            </div>
          </GlassCard>

          {/* Total Duration */}
          <GlassCard hover>
            <div className="flex items-start justify-between">
              <div className="flex-1">
                <p className="text-xs font-medium text-[#71717A] uppercase tracking-wider mb-2">Total Duration</p>
                <p className="text-3xl font-semibold text-[#FAFAFA]">{formatDuration(stats.totalDuration)}</p>
              </div>
              <div className="w-10 h-10 bg-purple-500/10 rounded-lg flex items-center justify-center">
                <Clock className="w-5 h-5 text-purple-400" />
              </div>
            </div>
          </GlassCard>

          {/* Total Cost */}
          <GlassCard hover>
            <div className="flex items-start justify-between">
              <div className="flex-1">
                <p className="text-xs font-medium text-[#71717A] uppercase tracking-wider mb-2">Total Cost</p>
                <p className="text-3xl font-semibold text-[#FAFAFA]">${stats.totalCost.toFixed(2)}</p>
              </div>
              <div className="w-10 h-10 bg-yellow-500/10 rounded-lg flex items-center justify-center">
                <DollarSign className="w-5 h-5 text-yellow-400" />
              </div>
            </div>
          </GlassCard>
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Recent Calls */}
          {/* Recent Calls */}
          <GlassCard>
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-lg font-semibold text-[#FAFAFA]">Recent Calls</h2>
              <button
                onClick={() => router.push('/calls')}
                className="text-sm text-blue-400 hover:text-blue-300 transition-colors"
              >
                View all →
              </button>
            </div>
            
            {calls.length === 0 ? (
              <div className="text-center py-12">
                <div className="w-12 h-12 bg-[#1A1A1A] rounded-lg flex items-center justify-center mx-auto mb-3">
                  <PhoneCall className="w-6 h-6 text-[#52525B]" />
                </div>
                <p className="text-sm text-[#71717A]">No calls yet</p>
              </div>
            ) : (
              <div className="space-y-2">
                {calls.map((call) => (
                  <div
                    key={call.id}
                    className="p-3 bg-[#0A0A0A] border border-[#1F1F1F] rounded-lg hover:bg-[#111111] hover:border-[#2A2A2A] transition-all cursor-pointer"
                    onClick={() => router.push(`/calls/${call.id}`)}
                  >
                    <div className="flex items-center justify-between mb-2">
                      <span className="font-medium text-[#FAFAFA] text-sm">{call.to_number}</span>
                      <StatusDot 
                        status={call.status === 'completed' ? 'active' : call.status === 'failed' ? 'error' : 'idle'}
                      />
                    </div>
                    <div className="flex items-center justify-between text-xs text-[#71717A]">
                      <span>{call.agent_name}</span>
                      <span>{call.duration_seconds}s · ${call.cost.toFixed(3)}</span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </GlassCard>

          {/* Top Agents */}
          <GlassCard>
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-lg font-semibold text-white">Your Agents</h2>
              <button
                onClick={() => router.push('/agents')}
                className="text-sm text-blue-400 hover:text-blue-300"
              >
                View all →
              </button>
            </div>

            {agents.length === 0 ? (
              <div className="text-center py-8 text-gray-400">
                <Bot className="w-12 h-12 mx-auto mb-3 opacity-50" />
                <p>No agents yet</p>
                <button
                  onClick={() => router.push('/agents/create')}
                  className="mt-4 px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600"
                >
                  Create Agent
                </button>
              </div>
            ) : (
              <div className="space-y-3">
                {agents.map((agent) => (
                  <div
                    key={agent.id}
                    className="p-4 bg-white/5 rounded-lg hover:bg-white/10 transition-colors cursor-pointer"
                    onClick={() => router.push(`/agents/${agent.id}/edit`)}
                  >
                    <div className="flex items-center justify-between mb-2">
                      <span className="font-medium text-white">{agent.name}</span>
                      <StatusDot status="active" />
                    </div>
                    <div className="grid grid-cols-3 gap-2 text-xs text-gray-400">
                      <div>
                        <span className="block text-gray-500">Calls</span>
                        <span className="text-white font-medium">{agent.total_calls}</span>
                      </div>
                      <div>
                        <span className="block text-gray-500">Duration</span>
                        <span className="text-white font-medium">{formatDuration(agent.total_duration_seconds)}</span>
                      </div>
                      <div>
                        <span className="block text-gray-500">Cost</span>
                        <span className="text-white font-medium">${agent.total_cost.toFixed(2)}</span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </GlassCard>
        </div>

        {/* Quick Actions */}
        <GlassCard>
          <h2 className="text-lg font-semibold text-white mb-4">Quick Actions</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <button
              onClick={() => router.push('/agents/create')}
              className="p-4 bg-blue-500/10 border border-blue-500/20 rounded-lg hover:bg-blue-500/20 transition-colors text-left group"
            >
              <Bot className="w-8 h-8 text-blue-400 mb-2 group-hover:scale-110 transition-transform" />
              <h3 className="font-medium text-white mb-1">Create Agent</h3>
              <p className="text-sm text-gray-400">Set up a new AI voice agent</p>
            </button>

            <button
              onClick={() => router.push('/calls')}
              className="p-4 bg-green-500/10 border border-green-500/20 rounded-lg hover:bg-green-500/20 transition-colors text-left group"
            >
              <PhoneCall className="w-8 h-8 text-green-400 mb-2 group-hover:scale-110 transition-transform" />
              <h3 className="font-medium text-white mb-1">Make Call</h3>
              <p className="text-sm text-gray-400">Dispatch a call with your agent</p>
            </button>

            <button
              onClick={() => router.push('/analytics')}
              className="p-4 bg-purple-500/10 border border-purple-500/20 rounded-lg hover:bg-purple-500/20 transition-colors text-left group"
            >
              <TrendingUp className="w-8 h-8 text-purple-400 mb-2 group-hover:scale-110 transition-transform" />
              <h3 className="font-medium text-white mb-1">View Analytics</h3>
              <p className="text-sm text-gray-400">Track performance metrics</p>
            </button>
          </div>
        </GlassCard>
      </div>
    </LayoutWrapper>
  );
}
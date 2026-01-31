'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import LayoutWrapper from '@/components/LayoutWrapper';
import { GlassCard } from '@/components/ui/GlassCard';
import { StatusDot } from '@/components/ui/StatusDot';
import MakeCallModal from '@/components/MakeCallModal';
import { agentsAPI } from '@/lib/api/agents';
import { Bot, Plus, Phone, Clock, DollarSign, Search, Edit } from 'lucide-react';
import { toast } from 'sonner';
import { AgentCardSkeleton } from '@/components/ui/LoadingSkeleton';
import { EmptyState } from '@/components/ui/EmptyState';


export default function AgentsPage() {
  const router = useRouter();
  const [agents, setAgents] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedAgent, setSelectedAgent] = useState<any>(null);
  const [showCallModal, setShowCallModal] = useState(false);

  useEffect(() => {
    loadAgents();
  }, []);

  const loadAgents = async () => {
    try {
      const response = await agentsAPI.list();
      setAgents(response.agents || []);
    } catch (error: any) {
      console.error('Failed to load agents:', error);
      toast.error('Failed to load agents');
    } finally {
      setLoading(false);
    }
  };

  const handleMakeCall = (agent: any) => {
    setSelectedAgent(agent);
    setShowCallModal(true);
  };

  const filteredAgents = agents.filter(agent =>
    agent.name.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const formatDuration = (seconds: number) => {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    return hours > 0 ? `${hours}h ${minutes}m` : `${minutes}m`;
  };

  if (loading) {
        return (
          <LayoutWrapper>
            <div className="space-y-6">
              <div className="flex items-center justify-between">
                <div>
                  <h1 className="text-3xl font-semibold text-[#FAFAFA] mb-2">Agent Setup</h1>
                  <p className="text-[#71717A]">Manage your AI voice agents</p>
                </div>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {Array.from({ length: 6 }).map((_, i) => (
                  <AgentCardSkeleton key={i} />
                ))}
              </div>
            </div>
          </LayoutWrapper>
        );
      }

  return (
    <LayoutWrapper>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-semibold text-white mb-2">Agent Setup</h1>
            <p className="text-gray-400">Manage your AI voice agents</p>
          </div>
          <button
            onClick={() => router.push('/agents/create')}
            className="flex items-center gap-2 px-6 py-3 bg-blue-500 hover:bg-blue-600 text-white rounded-lg font-medium transition-colors btn-primary-glow"
          >
            <Plus className="w-5 h-5" />
            Create Agent
          </button>
        </div>

        {/* Search Bar */}
        <GlassCard>
          <div className="relative">
            <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
            <input
              type="text"
              placeholder="Search agents..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-12 pr-4 py-3 bg-black/30 border border-white/10 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-blue-500/50"
            />
          </div>
        </GlassCard>

        {/* Agents Grid */}
        {filteredAgents.length === 0 ? (
           <GlassCard>
            <EmptyState
              icon={Bot}
              title={searchQuery ? 'No agents found' : 'No agents yet'}
              description={searchQuery ? 'Try a different search term' : 'Create your first AI voice agent to get started'}
              action={!searchQuery ? {
                label: 'Create Agent',
                onClick: () => router.push('/agents/create')
              } : undefined}
            />
          </GlassCard>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {filteredAgents.map((agent) => (
              <GlassCard key={agent.id} hover>
              <div className="space-y-4">
                {/* Agent Header */}
                <div className="flex items-start justify-between">
                  <div className="flex-1 min-w-0">
                    <h3 className="text-base font-semibold text-[#FAFAFA] mb-1 truncate">{agent.name}</h3>
                    <p className="text-sm text-[#71717A] line-clamp-2">{agent.description || 'No description'}</p>
                  </div>
                  <StatusDot status="active" />
                </div>

                {/* Stats */}
                <div className="grid grid-cols-3 gap-3 py-3 border-y border-[#1F1F1F]">
                  <div>
                    <div className="flex items-center gap-1.5 text-[#71717A] mb-1">
                      <Phone className="w-3.5 h-3.5" />
                      <span className="text-xs font-medium">Calls</span>
                    </div>
                    <p className="text-lg font-semibold text-[#FAFAFA]">{agent.total_calls}</p>
                  </div>
                  <div>
                    <div className="flex items-center gap-1.5 text-[#71717A] mb-1">
                      <Clock className="w-3.5 h-3.5" />
                      <span className="text-xs font-medium">Duration</span>
                    </div>
                    <p className="text-lg font-semibold text-[#FAFAFA]">{formatDuration(agent.total_duration_seconds)}</p>
                  </div>
                  <div>
                    <div className="flex items-center gap-1.5 text-[#71717A] mb-1">
                      <DollarSign className="w-3.5 h-3.5" />
                      <span className="text-xs font-medium">Cost</span>
                    </div>
                    <p className="text-lg font-semibold text-[#FAFAFA]">${agent.total_cost.toFixed(2)}</p>
                  </div>
                </div>

                {/* Actions */}
                <div className="flex gap-2">
                  <button
                    onClick={() => handleMakeCall(agent)}
                    className="flex-1 flex items-center justify-center gap-2 px-3 py-2 bg-green-500/10 border border-green-500/20 text-green-400 rounded-lg hover:bg-green-500/20 transition-all text-sm font-medium"
                  >
                    <Phone className="w-4 h-4" />
                    Call
                  </button>
                  <button
                    onClick={() => router.push(`/agents/${agent.id}/edit`)}
                    className="flex-1 flex items-center justify-center gap-2 px-3 py-2 bg-blue-500/10 border border-blue-500/20 text-blue-400 rounded-lg hover:bg-blue-500/20 transition-all text-sm font-medium"
                  >
                    <Edit className="w-4 h-4" />
                    Edit
                  </button>
                </div>
              </div>
            </GlassCard>
            ))}
          </div>
        )}
      </div>

      {/* Make Call Modal */}
      {showCallModal && selectedAgent && (
        <MakeCallModal
          agent={selectedAgent}
          onClose={() => {
            setShowCallModal(false);
            setSelectedAgent(null);
          }}
          onSuccess={() => {
            toast.success('Call dispatched successfully!');
            setShowCallModal(false);
            setSelectedAgent(null);
          }}
        />
      )}
    </LayoutWrapper>
  );
}
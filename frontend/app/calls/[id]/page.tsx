'use client';

import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import LayoutWrapper from '@/components/LayoutWrapper';
import { GlassCard } from '@/components/ui/GlassCard';
import { StatusDot } from '@/components/ui/StatusDot';
import { callsAPI } from '@/lib/api/calls';
import { 
  Phone, 
  Clock, 
  DollarSign, 
  Download, 
  Play,
  ArrowLeft,
  MessageSquare,
  TrendingUp,
  User
} from 'lucide-react';
import { toast } from 'sonner';

export default function CallDetailsPage() {
  const params = useParams();
  const router = useRouter();
  const callId = params.id as string;
  
  const [call, setCall] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadCall();
  }, [callId]);

  const loadCall = async () => {
    try {
      const response = await callsAPI.getById(parseInt(callId));
      setCall(response);
    } catch (error) {
      console.error('Failed to load call:', error);
      toast.error('Failed to load call details');
    } finally {
      setLoading(false);
    }
  };

  const getStatusDot = (status: string): 'active' | 'idle' | 'error' => {
    switch (status) {
      case 'completed': return 'active';
      case 'failed': return 'error';
      default: return 'idle';
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed': return 'text-green-400 bg-green-500/10';
      case 'in-progress': return 'text-blue-400 bg-blue-500/10';
      case 'failed': return 'text-red-400 bg-red-500/10';
      case 'queued': return 'text-yellow-400 bg-yellow-500/10';
      default: return 'text-gray-400 bg-gray-500/10';
    }
  };

  const formatDuration = (seconds: number) => {
    const minutes = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${minutes}:${secs.toString().padStart(2, '0')}`;
  };

  if (loading) {
    return (
      <LayoutWrapper>
        <div className="flex items-center justify-center h-full">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500"></div>
        </div>
      </LayoutWrapper>
    );
  }

  if (!call) {
    return (
      <LayoutWrapper>
        <div className="flex items-center justify-center h-full">
          <div className="text-center">
            <h2 className="text-2xl font-semibold text-white mb-2">Call not found</h2>
            <button
              onClick={() => router.push('/calls')}
              className="px-6 py-3 bg-blue-500 text-white rounded-lg"
            >
              Back to Calls
            </button>
          </div>
        </div>
      </LayoutWrapper>
    );
  }

  return (
    <LayoutWrapper>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex items-center gap-4">
          <button
            onClick={() => router.push('/calls')}
            className="p-2 hover:bg-white/5 rounded-lg transition-colors"
          >
            <ArrowLeft className="w-5 h-5 text-gray-400" />
          </button>
          <div>
            <h1 className="text-3xl font-semibold text-white mb-2">Call Details</h1>
            <p className="text-gray-400">View call information and transcript</p>
          </div>
        </div>

        {/* Call Overview */}
        <GlassCard>
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center gap-4">
              <div className="w-16 h-16 bg-blue-500/10 rounded-xl flex items-center justify-center">
                <Phone className="w-8 h-8 text-blue-400" />
              </div>
              <div>
                <h2 className="text-2xl font-semibold text-white mb-1">{call.to_number}</h2>
                <div className="flex items-center gap-3">
                  <StatusDot status={getStatusDot(call.status)} />
                  <span className={`px-3 py-1 rounded-full text-xs font-medium ${getStatusColor(call.status)}`}>
                    {call.status}
                  </span>
                </div>
              </div>
            </div>
            {call.recording_url && (
              <button className="flex items-center gap-2 px-4 py-2 bg-blue-500/10 border border-blue-500/20 text-blue-400 rounded-lg hover:bg-blue-500/20 transition-colors">
                <Download className="w-4 h-4" />
                Download Recording
              </button>
            )}
          </div>

          <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
            <div className="p-4 bg-white/5 rounded-lg">
              <div className="flex items-center gap-2 text-gray-400 mb-2">
                <User className="w-4 h-4" />
                <span className="text-sm">Agent</span>
              </div>
              <p className="text-lg font-semibold text-white">{call.agent_name}</p>
            </div>

            <div className="p-4 bg-white/5 rounded-lg">
              <div className="flex items-center gap-2 text-gray-400 mb-2">
                <Clock className="w-4 h-4" />
                <span className="text-sm">Duration</span>
              </div>
              <p className="text-lg font-semibold text-white">{formatDuration(call.duration_seconds)}</p>
            </div>

            <div className="p-4 bg-white/5 rounded-lg">
              <div className="flex items-center gap-2 text-gray-400 mb-2">
                <DollarSign className="w-4 h-4" />
                <span className="text-sm">Cost</span>
              </div>
              <p className="text-lg font-semibold text-white">${call.cost.toFixed(3)}</p>
            </div>

            <div className="p-4 bg-white/5 rounded-lg">
              <div className="flex items-center gap-2 text-gray-400 mb-2">
                <TrendingUp className="w-4 h-4" />
                <span className="text-sm">Sentiment</span>
              </div>
              <p className="text-lg font-semibold text-white">{call.sentiment || 'N/A'}</p>
            </div>
          </div>
        </GlassCard>

        {/* Recording */}
        {call.recording_url && (
          <GlassCard>
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold text-white">Recording</h3>
              <Play className="w-5 h-5 text-gray-400" />
            </div>
            <audio controls className="w-full">
              <source src={call.recording_url} type="audio/mpeg" />
              Your browser does not support the audio element.
            </audio>
          </GlassCard>
        )}

        {/* Transcript */}
        <GlassCard>
          <div className="flex items-center gap-2 mb-4">
            <MessageSquare className="w-5 h-5 text-gray-400" />
            <h3 className="text-lg font-semibold text-white">Transcript</h3>
          </div>
          {call.transcription ? (
            <div className="space-y-3 max-h-96 overflow-y-auto">
              <div className="p-4 bg-white/5 rounded-lg">
                <pre className="text-sm text-gray-300 whitespace-pre-wrap font-sans">
                  {typeof call.transcription === 'string' 
                    ? call.transcription 
                    : JSON.stringify(call.transcription, null, 2)
                  }
                </pre>
              </div>
            </div>
          ) : (
            <div className="text-center py-8 text-gray-400">
              <MessageSquare className="w-12 h-12 mx-auto mb-3 opacity-50" />
              <p>No transcript available</p>
            </div>
          )}
        </GlassCard>

        {/* Call Metadata */}
        <GlassCard>
          <h3 className="text-lg font-semibold text-white mb-4">Call Information</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <p className="text-sm text-gray-400 mb-1">Call ID</p>
              <p className="text-white font-mono">{call.omnidim_call_id || call.id}</p>
            </div>
            <div>
              <p className="text-sm text-gray-400 mb-1">From Number</p>
              <p className="text-white">{call.from_number || 'N/A'}</p>
            </div>
            <div>
              <p className="text-sm text-gray-400 mb-1">Started At</p>
              <p className="text-white">
                {call.started_at ? new Date(call.started_at).toLocaleString() : 'N/A'}
              </p>
            </div>
            <div>
              <p className="text-sm text-gray-400 mb-1">Ended At</p>
              <p className="text-white">
                {call.ended_at ? new Date(call.ended_at).toLocaleString() : 'N/A'}
              </p>
            </div>
          </div>
        </GlassCard>
      </div>
    </LayoutWrapper>
  );
}
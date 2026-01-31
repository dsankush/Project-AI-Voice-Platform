'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import LayoutWrapper from '@/components/LayoutWrapper';
import { GlassCard } from '@/components/ui/GlassCard';
import { StatusDot } from '@/components/ui/StatusDot';
import { callsAPI } from '@/lib/api/calls';
import { Phone, Clock, DollarSign, TrendingUp, Search, Filter, Download } from 'lucide-react';
import { toast } from 'sonner';
import { EmptyState } from '@/components/ui/EmptyState';

export default function CallsPage() {
  const router = useRouter();
  const [calls, setCalls] = useState<any[]>([]);
  const [stats, setStats] = useState({
    total: 0,
    completed: 0,
    duration: 0,
    cost: 0
  });
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState('all');
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);

  useEffect(() => {
    loadCalls();
  }, [page, statusFilter]);

  const loadCalls = async () => {
    try {
      const response = await callsAPI.list(page, 20, statusFilter === 'all' ? undefined : statusFilter);
      setCalls(response.calls || []);
      setTotalPages(Math.ceil(response.total / 20));
      
      // Calculate stats
      const allCalls = response.calls || [];
      const completed = allCalls.filter((c: any) => c.status === 'completed').length;
      const duration = allCalls.reduce((sum: number, c: any) => sum + (c.duration_seconds || 0), 0);
      const cost = allCalls.reduce((sum: number, c: any) => sum + (c.cost || 0), 0);
      
      setStats({
        total: response.total,
        completed,
        duration,
        cost
      });
    } catch (error) {
      console.error('Failed to load calls:', error);
      toast.error('Failed to load calls');
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status: string) => {
  switch (status) {
    case 'completed': return 'text-green-400 bg-green-500/10 border border-green-500/20';
    case 'in-progress': return 'text-blue-400 bg-blue-500/10 border border-blue-500/20';
    case 'failed': return 'text-red-400 bg-red-500/10 border border-red-500/20';
    case 'queued': return 'text-yellow-400 bg-yellow-500/10 border border-yellow-500/20';
    default: return 'text-[#71717A] bg-[#1A1A1A] border border-[#1F1F1F]';
  }
};

  const getStatusDot = (status: string): 'active' | 'idle' | 'error' => {
    switch (status) {
      case 'completed': return 'active';
      case 'failed': return 'error';
      default: return 'idle';
    }
  };

  const formatDuration = (seconds: number) => {
    const minutes = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${minutes}:${secs.toString().padStart(2, '0')}`;
  };

  const filteredCalls = calls.filter(call =>
    call.to_number.includes(searchQuery) || 
    call.agent_name.toLowerCase().includes(searchQuery.toLowerCase())
  );

  if (loading) {
    return (
      <LayoutWrapper>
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
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-semibold text-white mb-2">Call History</h1>
            <p className="text-gray-400">View and manage your call records</p>
          </div>
          <button className="flex items-center gap-2 px-6 py-3 bg-white/5 hover:bg-white/10 border border-white/10 text-white rounded-lg font-medium transition-colors">
            <Download className="w-5 h-5" />
            Export
          </button>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <GlassCard hover>
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-400 mb-1">Total Calls</p>
                <p className="text-3xl font-semibold text-white">{stats.total}</p>
              </div>
              <div className="w-12 h-12 bg-blue-500/10 rounded-xl flex items-center justify-center">
                <Phone className="w-6 h-6 text-blue-400" />
              </div>
            </div>
          </GlassCard>

          <GlassCard hover>
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-400 mb-1">Completed</p>
                <p className="text-3xl font-semibold text-white">{stats.completed}</p>
              </div>
              <div className="w-12 h-12 bg-green-500/10 rounded-xl flex items-center justify-center">
                <TrendingUp className="w-6 h-6 text-green-400" />
              </div>
            </div>
          </GlassCard>

          <GlassCard hover>
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-400 mb-1">Total Duration</p>
                <p className="text-3xl font-semibold text-white">{formatDuration(stats.duration)}</p>
              </div>
              <div className="w-12 h-12 bg-purple-500/10 rounded-xl flex items-center justify-center">
                <Clock className="w-6 h-6 text-purple-400" />
              </div>
            </div>
          </GlassCard>

          <GlassCard hover>
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-400 mb-1">Total Cost</p>
                <p className="text-3xl font-semibold text-white">${stats.cost.toFixed(2)}</p>
              </div>
              <div className="w-12 h-12 bg-yellow-500/10 rounded-xl flex items-center justify-center">
                <DollarSign className="w-6 h-6 text-yellow-400" />
              </div>
            </div>
          </GlassCard>
        </div>

        {/* Filters */}
        <GlassCard>
          <div className="flex flex-col md:flex-row gap-4">
            {/* Search */}
            <div className="flex-1 relative">
              <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
              <input
                type="text"
                placeholder="Search by phone number or agent..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-full pl-12 pr-4 py-3 bg-black/30 border border-white/10 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-blue-500/50"
              />
            </div>

            {/* Status Filter */}
            <div className="flex items-center gap-2">
              <Filter className="w-5 h-5 text-gray-400" />
              <select
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
                className="px-4 py-3 bg-black/30 border border-white/10 rounded-lg text-white focus:outline-none focus:border-blue-500/50"
              >
                <option value="all">All Status</option>
                <option value="completed">Completed</option>
                <option value="in-progress">In Progress</option>
                <option value="failed">Failed</option>
                <option value="queued">Queued</option>
              </select>
            </div>
          </div>
        </GlassCard>

        {/* Calls Table */}
        <GlassCard>
          {filteredCalls.length === 0 ? (
            <div className="text-center py-12">
              <Phone className="w-16 h-16 mx-auto mb-4 text-gray-500" />
              <h3 className="text-xl font-semibold text-white mb-2">No calls found</h3>
              <p className="text-gray-400">
                {searchQuery ? 'Try a different search term' : 'Make your first call to get started'}
              </p>

              <EmptyState
                  icon={Phone}
                  title="No calls found"
                  description={searchQuery ? 'Try a different search term' : 'Make your first call to get started'}
                />
            </div>
          ) : (
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-[#1F1F1F]">
                  <th className="text-left py-3 px-4 text-xs font-semibold text-[#71717A] uppercase tracking-wider">Phone Number</th>
                  <th className="text-left py-3 px-4 text-xs font-semibold text-[#71717A] uppercase tracking-wider">Agent</th>
                  <th className="text-left py-3 px-4 text-xs font-semibold text-[#71717A] uppercase tracking-wider">Status</th>
                  <th className="text-left py-3 px-4 text-xs font-semibold text-[#71717A] uppercase tracking-wider">Duration</th>
                  <th className="text-left py-3 px-4 text-xs font-semibold text-[#71717A] uppercase tracking-wider">Cost</th>
                  <th className="text-left py-3 px-4 text-xs font-semibold text-[#71717A] uppercase tracking-wider">Date</th>
                </tr>
              </thead>
              <tbody>
                {filteredCalls.map((call) => (
                  <tr
                    key={call.id}
                    onClick={() => router.push(`/calls/${call.id}`)}
                    className="border-b border-[#1F1F1F] hover:bg-[#111111] transition-colors cursor-pointer"
                  >
                    <td className="py-3 px-4">
                      <div className="flex items-center gap-2">
                        <Phone className="w-4 h-4 text-[#52525B]" />
                        <span className="font-mono text-sm text-[#FAFAFA]">{call.to_number}</span>
                      </div>
                    </td>
                    <td className="py-3 px-4">
                      <span className="text-sm text-[#A1A1AA]">{call.agent_name}</span>
                    </td>
                    <td className="py-3 px-4">
                      <div className="flex items-center gap-2">
                        <StatusDot status={getStatusDot(call.status)} />
                        <span className={`px-2 py-1 rounded-md text-xs font-medium ${getStatusColor(call.status)}`}>
                          {call.status}
                        </span>
                      </div>
                    </td>
                    <td className="py-3 px-4">
                      <span className="text-sm text-[#A1A1AA]">{formatDuration(call.duration_seconds)}</span>
                    </td>
                    <td className="py-3 px-4">
                      <span className="text-sm text-[#A1A1AA]">${call.cost.toFixed(3)}</span>
                    </td>
                    <td className="py-3 px-4">
                      <span className="text-sm text-[#71717A]">
                        {call.created_at ? new Date(call.created_at).toLocaleDateString() : '-'}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          )}

          {/* Pagination */}
          {totalPages > 1 && (
            <div className="flex items-center justify-between mt-6 pt-6 border-t border-white/10">
              <button
                onClick={() => setPage(p => Math.max(1, p - 1))}
                disabled={page === 1}
                className="px-4 py-2 bg-white/5 hover:bg-white/10 disabled:opacity-50 disabled:cursor-not-allowed border border-white/10 text-white rounded-lg transition-colors"
              >
                Previous
              </button>
              <span className="text-gray-400">
                Page {page} of {totalPages}
              </span>
              <button
                onClick={() => setPage(p => Math.min(totalPages, p + 1))}
                disabled={page === totalPages}
                className="px-4 py-2 bg-white/5 hover:bg-white/10 disabled:opacity-50 disabled:cursor-not-allowed border border-white/10 text-white rounded-lg transition-colors"
              >
                Next
              </button>
            </div>
          )}
        </GlassCard>
      </div>
    </LayoutWrapper>
  );
}
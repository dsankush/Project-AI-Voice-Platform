'use client';

import LayoutWrapper from '@/components/LayoutWrapper';
import { GlassCard } from '@/components/ui/GlassCard';
import { TrendingUp, Clock, DollarSign, BarChart3, PieChart, Activity } from 'lucide-react';

export default function AnalyticsPage() {
  return (
    <LayoutWrapper>
      <div className="space-y-6">
        {/* Header */}
        <div>
          <h1 className="text-3xl font-semibold text-white mb-2">Analytics</h1>
          <p className="text-gray-400">Track performance metrics and insights</p>
        </div>

        {/* Coming Soon Banner */}
        <GlassCard>
          <div className="text-center py-12">
            <div className="w-20 h-20 bg-gradient-to-br from-blue-500 to-purple-600 rounded-2xl flex items-center justify-center mx-auto mb-6">
              <BarChart3 className="w-10 h-10 text-white" />
            </div>
            <h2 className="text-2xl font-semibold text-white mb-3">Analytics Dashboard Coming Soon</h2>
            <p className="text-gray-400 max-w-md mx-auto mb-8">
              We're building powerful analytics to help you understand your call performance, costs, and agent efficiency.
            </p>
          </div>
        </GlassCard>

        {/* Feature Preview */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <GlassCard hover>
            <div className="text-center py-6">
              <div className="w-12 h-12 bg-blue-500/10 rounded-xl flex items-center justify-center mx-auto mb-4">
                <TrendingUp className="w-6 h-6 text-blue-400" />
              </div>
              <h3 className="text-lg font-semibold text-white mb-2">Performance Trends</h3>
              <p className="text-sm text-gray-400">
                Track call success rates, duration, and quality over time
              </p>
            </div>
          </GlassCard>

          <GlassCard hover>
            <div className="text-center py-6">
              <div className="w-12 h-12 bg-purple-500/10 rounded-xl flex items-center justify-center mx-auto mb-4">
                <Clock className="w-6 h-6 text-purple-400" />
              </div>
              <h3 className="text-lg font-semibold text-white mb-2">Call Analytics</h3>
              <p className="text-sm text-gray-400">
                Detailed insights into call patterns and agent performance
              </p>
            </div>
          </GlassCard>

          <GlassCard hover>
            <div className="text-center py-6">
              <div className="w-12 h-12 bg-yellow-500/10 rounded-xl flex items-center justify-center mx-auto mb-4">
                <DollarSign className="w-6 h-6 text-yellow-400" />
              </div>
              <h3 className="text-lg font-semibold text-white mb-2">Cost Insights</h3>
              <p className="text-sm text-gray-400">
                Monitor spending and optimize costs across agents
              </p>
            </div>
          </GlassCard>
        </div>
      </div>
    </LayoutWrapper>
  );
}
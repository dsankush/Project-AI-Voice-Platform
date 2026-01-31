'use client';

import { useState } from 'react';
import { callsAPI } from '@/lib/api/calls';
import { X, Phone, Loader2 } from 'lucide-react';
import { toast } from 'sonner';

interface MakeCallModalProps {
  agent: any;
  onClose: () => void;
  onSuccess: () => void;
}

export default function MakeCallModal({ agent, onClose, onSuccess }: MakeCallModalProps) {
  const [phoneNumber, setPhoneNumber] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    // E.164 validation
    const e164Regex = /^\+[1-9]\d{1,14}$/;
    if (!e164Regex.test(phoneNumber)) {
      toast.error('Please enter a valid phone number in E.164 format (e.g., +1234567890)');
      return;
    }

    setLoading(true);

    try {
      await callsAPI.dispatch({
        agent_id: agent.id,
        to_number: phoneNumber,
        variables: {}
      });

      toast.success('Call dispatched successfully!');
      onSuccess();
    } catch (error: any) {
      console.error('Failed to dispatch call:', error);
      toast.error(error.response?.data?.detail || 'Failed to dispatch call');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black/80 backdrop-blur-sm flex items-center justify-center z-50 p-4">
      <div className="glass-card max-w-md w-full p-6 relative">
        {/* Close Button */}
        <button
          onClick={onClose}
          className="absolute top-4 right-4 p-2 hover:bg-white/10 rounded-lg transition-colors"
        >
          <X className="w-5 h-5 text-gray-400" />
        </button>

        {/* Header */}
        <div className="flex items-center gap-3 mb-6">
          <div className="w-12 h-12 bg-green-500/10 rounded-xl flex items-center justify-center">
            <Phone className="w-6 h-6 text-green-400" />
          </div>
          <div>
            <h2 className="text-xl font-semibold text-white">Make Call</h2>
            <p className="text-sm text-gray-400">Dispatch call with {agent.name}</p>
          </div>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Phone Number <span className="text-red-400">*</span>
            </label>
            <input
              type="tel"
              value={phoneNumber}
              onChange={(e) => setPhoneNumber(e.target.value)}
              className="w-full px-4 py-3 bg-black/30 border border-white/10 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-green-500/50"
              placeholder="+1234567890"
              required
            />
            <p className="mt-2 text-xs text-gray-500">
              Enter phone number in E.164 format (e.g., +916395687260)
            </p>
          </div>

          {/* Agent Info */}
          <div className="p-4 bg-white/5 rounded-lg">
            <p className="text-sm text-gray-400 mb-1">Agent</p>
            <p className="text-white font-medium">{agent.name}</p>
            {agent.description && (
              <p className="text-sm text-gray-400 mt-1">{agent.description}</p>
            )}
          </div>

          {/* Actions */}
          <div className="flex gap-3 pt-2">
            <button
              type="button"
              onClick={onClose}
              className="flex-1 px-4 py-3 bg-white/5 border border-white/10 hover:bg-white/10 text-white rounded-lg font-medium transition-colors"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={loading}
              className="flex-1 flex items-center justify-center gap-2 px-4 py-3 bg-green-500 hover:bg-green-600 disabled:bg-green-500/50 disabled:cursor-not-allowed text-white rounded-lg font-medium transition-colors"
            >
              {loading ? (
                <>
                  <Loader2 className="w-5 h-5 animate-spin" />
                  Dispatching...
                </>
              ) : (
                <>
                  <Phone className="w-5 h-5" />
                  Dispatch Call
                </>
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
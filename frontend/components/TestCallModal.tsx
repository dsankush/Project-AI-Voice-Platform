'use client';

import { useState } from 'react';
import { X, Phone, Loader2 } from 'lucide-react';

interface TestCallModalProps {
  onClose: () => void;
  onSubmit: (phoneNumber: string) => Promise<void>;
}

export default function TestCallModal({ onClose, onSubmit }: TestCallModalProps) {
  const [phoneNumber, setPhoneNumber] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    const e164Regex = /^\+[1-9]\d{1,14}$/;
    if (!e164Regex.test(phoneNumber)) {
      alert('Please enter a valid phone number in E.164 format (e.g., +1234567890)');
      return;
    }

    setLoading(true);
    try {
      await onSubmit(phoneNumber);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black/80 backdrop-blur-sm flex items-center justify-center z-50 p-4">
      <div className="glass-card max-w-md w-full p-6 relative">
        <button
          onClick={onClose}
          className="absolute top-4 right-4 p-2 hover:bg-white/10 rounded-lg transition-colors"
        >
          <X className="w-5 h-5 text-[#71717A]" />
        </button>

        <div className="flex items-center gap-3 mb-6">
          <div className="w-12 h-12 bg-blue-500/10 rounded-xl flex items-center justify-center">
            <Phone className="w-6 h-6 text-blue-400" />
          </div>
          <div>
            <h2 className="text-xl font-semibold text-[#FAFAFA]">Get Test Call</h2>
            <p className="text-sm text-[#71717A]">Receive a call from your agent</p>
          </div>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-[#A1A1AA] mb-2">
              Your Phone Number <span className="text-red-400">*</span>
            </label>
            <input
              type="tel"
              value={phoneNumber}
              onChange={(e) => setPhoneNumber(e.target.value)}
              className="w-full px-4 py-3 bg-[#111111] border border-[#1F1F1F] rounded-lg text-[#FAFAFA] placeholder-[#52525B] focus:outline-none focus:border-blue-500"
              placeholder="+1234567890"
              required
            />
            <p className="mt-2 text-xs text-[#71717A]">
              Enter phone number in E.164 format (e.g., +916395687260)
            </p>
          </div>

          <div className="flex gap-3 pt-2">
            <button
              type="button"
              onClick={onClose}
              className="flex-1 px-4 py-3 bg-[#111111] border border-[#1F1F1F] hover:bg-[#1A1A1A] text-[#FAFAFA] rounded-lg font-medium transition-colors"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={loading}
              className="flex-1 flex items-center justify-center gap-2 px-4 py-3 bg-blue-500 hover:bg-blue-600 disabled:opacity-50 text-white rounded-lg font-medium transition-colors"
            >
              {loading ? (
                <>
                  <Loader2 className="w-5 h-5 animate-spin" />
                  Calling...
                </>
              ) : (
                <>
                  <Phone className="w-5 h-5" />
                  Get Call
                </>
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
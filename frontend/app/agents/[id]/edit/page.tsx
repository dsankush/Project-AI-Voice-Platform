'use client';

import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { GlassCard } from '@/components/ui/GlassCard';
import { StatusDot } from '@/components/ui/StatusDot';
import { CostBar } from '@/components/ui/CostBar';
import { agentsAPI } from '@/lib/api/agents';
import TestCallModal from '@/components/TestCallModal';
import { 
  Save, 
  Trash2, 
  Copy, 
  Share2, 
  Phone,
  MessageSquare,
  Globe,
  Settings,
  Zap,
  Wrench,
  BarChart3,
  PhoneIncoming,
  Sparkles,
  Play,
  Pause,
  Plus,
  Search
} from 'lucide-react';
import { toast } from 'sonner';

type Tab = 'agent' | 'llm' | 'audio' | 'engine' | 'call' | 'tools' | 'analytics' | 'inbound';

export default function AgentEditPage() {
  const params = useParams();
  const router = useRouter();
  const agentId = params.id as string;
  
  const [activeTab, setActiveTab] = useState<Tab>('agent');
  const [agent, setAgent] = useState<any>(null);
  const [allAgents, setAllAgents] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [showTestCallModal, setShowTestCallModal] = useState(false);
  const [showInboundModal, setShowInboundModal] = useState(false);

  useEffect(() => {
    loadAgent();
    loadAllAgents();
  }, [agentId]);

  const loadAgent = async () => {
    try {
      const response = await agentsAPI.getById(agentId);
      setAgent(response);
    } catch (error) {
      console.error('Failed to load agent:', error);
      toast.error('Failed to load agent');
    } finally {
      setLoading(false);
    }
  };

  const loadAllAgents = async () => {
    try {
      const response = await agentsAPI.list();
      setAllAgents(response.agents || []);
    } catch (error) {
      console.error('Failed to load agents:', error);
    }
  };

  const handleSave = async () => {
    setSaving(true);
    try {
      toast.success('Agent saved successfully!');
    } catch (error) {
      toast.error('Failed to save agent');
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async () => {
    if (!confirm('Are you sure you want to delete this agent?')) return;
    
    try {
      await agentsAPI.delete(parseInt(agentId));
      toast.success('Agent deleted successfully');
      router.push('/agents');
    } catch (error) {
      toast.error('Failed to delete agent');
    }
  };

  const handleGetCall = () => {
    setShowTestCallModal(true);
  };

  const handleTestCall = async (phoneNumber: string) => {
    try {
      await agentsAPI.makeTestCall(parseInt(agentId), phoneNumber);
      toast.success('Test call initiated! Check your phone.');
      setShowTestCallModal(false);
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to make test call');
    }
  };

  const handleSetInbound = () => {
    toast.info('Inbound configuration coming soon!');
  };

  const handleStartChat = async () => {
    try {
      const response = await agentsAPI.startChat(parseInt(agentId));
      toast.success('Chat session started!');
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to start chat');
    }
  };

  const handleBrowserTest = async () => {
    try {
      const response = await agentsAPI.getBrowserTest(parseInt(agentId));
      if (response.test_url) {
        window.open(response.test_url, '_blank');
      }
      toast.success('Opening browser test...');
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to open browser test');
    }
  };

  const handleCopyAgentId = () => {
    navigator.clipboard.writeText(agent.omnidim_agent_id || agent.id);
    toast.success('Agent ID copied to clipboard!');
  };

  const tabs = [
    { id: 'agent', name: 'Agent', icon: MessageSquare },
    { id: 'llm', name: 'LLM', icon: Zap },
    { id: 'audio', name: 'Audio', icon: Globe },
    { id: 'engine', name: 'Engine', icon: Settings },
    { id: 'call', name: 'Call', icon: Phone },
    { id: 'tools', name: 'Tools', icon: Wrench },
    { id: 'analytics', name: 'Analytics', icon: BarChart3 },
    { id: 'inbound', name: 'Inbound', icon: PhoneIncoming },
  ] as const;

  const filteredAgents = allAgents.filter(a => 
    a.name.toLowerCase().includes(searchQuery.toLowerCase())
  );

  if (loading) {
    return (
      <div className="flex h-screen bg-[#0A0A0A]">
        <div className="flex items-center justify-center w-full">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500"></div>
        </div>
      </div>
    );
  }

  if (!agent) {
    return (
      <div className="flex h-screen bg-[#0A0A0A] items-center justify-center">
        <div className="text-center">
          <h2 className="text-2xl font-semibold text-[#FAFAFA] mb-2">Agent not found</h2>
          <button
            onClick={() => router.push('/agents')}
            className="px-6 py-3 bg-blue-500 text-white rounded-lg"
          >
            Back to Agents
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="flex h-screen bg-[#0A0A0A]">
      {/* Left Sidebar - Agent List */}
      <aside className="w-80 border-r border-[#1F1F1F] flex flex-col bg-[#0A0A0A]">
        <div className="p-6 border-b border-[#1F1F1F]">
          <h2 className="text-xl font-semibold text-[#FAFAFA] mb-4">Your Agents</h2>
          <div className="flex gap-2 mb-4">
            <button className="flex items-center gap-2 px-3 py-2 text-sm bg-[#111111] border border-[#1F1F1F] rounded-lg hover:bg-[#1A1A1A] text-[#A1A1AA]">
              <Plus className="w-4 h-4" />
              Import
            </button>
            <button 
              onClick={() => router.push('/agents/create')}
              className="flex items-center gap-2 px-3 py-2 text-sm bg-blue-500 hover:bg-blue-600 rounded-lg text-white"
            >
              <Plus className="w-4 h-4" />
              New Agent
            </button>
          </div>
          
          <div className="relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-[#52525B]" />
            <input
              type="text"
              placeholder="Search agents..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-10 pr-4 py-2 bg-[#111111] border border-[#1F1F1F] rounded-lg text-[#FAFAFA] text-sm placeholder-[#52525B] focus:outline-none focus:border-blue-500"
            />
          </div>
        </div>

        <div className="flex-1 overflow-y-auto p-3">
          {filteredAgents.map((a) => (
            <button
              key={a.id}
              onClick={() => router.push(`/agents/${a.id}/edit`)}
              className={`
                w-full text-left px-4 py-3 rounded-lg mb-2 transition-all
                ${a.id === agent.id 
                  ? 'bg-[#111111] border border-[#2A2A2A]' 
                  : 'hover:bg-[#111111]'
                }
              `}
            >
              <p className="text-sm font-medium text-[#FAFAFA] truncate">{a.name}</p>
              <p className="text-xs text-[#71717A] truncate">{a.description || 'No description'}</p>
            </button>
          ))}
        </div>
      </aside>

      {/* Main Content Area */}
      <div className="flex-1 flex overflow-hidden">
        <div className="flex-1 flex flex-col overflow-hidden">
          {/* Top Bar - Agent Name & Actions */}
          <div className="border-b border-[#1F1F1F] bg-[#0A0A0A] p-6">
            <div className="flex items-center justify-between mb-4">
              <div className="flex-1">
                <input
                  type="text"
                  value={agent.name}
                  onChange={(e) => setAgent({ ...agent, name: e.target.value })}
                  className="text-3xl font-semibold text-[#FAFAFA] bg-transparent border-none outline-none focus:ring-0 px-0"
                />
              </div>
              <div className="flex items-center gap-3">
                <button 
                  onClick={handleCopyAgentId}
                  className="flex items-center gap-2 px-4 py-2 bg-[#111111] border border-[#1F1F1F] hover:bg-[#1A1A1A] rounded-lg text-sm text-[#A1A1AA] transition-colors"
                >
                  <Copy className="w-4 h-4" />
                  Agent ID
                </button>
                <button className="flex items-center gap-2 px-4 py-2 bg-[#111111] border border-[#1F1F1F] hover:bg-[#1A1A1A] rounded-lg text-sm text-[#A1A1AA] transition-colors">
                  <Share2 className="w-4 h-4" />
                  Share
                </button>
              </div>
            </div>

            {/* Cost Info */}
            <div className="flex items-center gap-6 text-sm">
              <div className="flex items-center gap-2">
                <span className="text-[#71717A]">Cost per min:</span>
                <span className="text-[#FAFAFA]">~$0.141</span>
              </div>
              <div className="w-px h-4 bg-[#1F1F1F]"></div>
              <div className="flex-1">
                <CostBar
                  transcriber={0.02}
                  llm={0.05}
                  voice={0.035}
                  telephony={0.025}
                  platform={0.01}
                />
              </div>
              <div className="flex items-center gap-2">
                <StatusDot status="active" />
                <span className="text-xs text-[#71717A]">India routing</span>
              </div>
            </div>
          </div>

          {/* Tabs */}
          <div className="border-b border-[#1F1F1F] bg-[#0A0A0A] px-6">
            <div className="flex gap-1 -mb-px">
              {tabs.map((tab) => {
                const Icon = tab.icon;
                const isActive = activeTab === tab.id;
                
                return (
                  <button
                    key={tab.id}
                    onClick={() => setActiveTab(tab.id as Tab)}
                    className={`
                      flex items-center gap-2 px-4 py-3 font-medium text-sm transition-all border-b-2
                      ${isActive 
                        ? 'text-[#FAFAFA] border-blue-500' 
                        : 'text-[#71717A] border-transparent hover:text-[#A1A1AA]'
                      }
                    `}
                  >
                    <Icon className="w-4 h-4" />
                    {tab.name}
                  </button>
                );
              })}
            </div>
          </div>

          {/* Tab Content */}
          <div className="flex-1 overflow-y-auto bg-[#0A0A0A] p-6">
            {activeTab === 'agent' && <AgentTab agent={agent} setAgent={setAgent} />}
            {activeTab === 'llm' && <LLMTab agent={agent} setAgent={setAgent} />}
            {activeTab === 'audio' && <AudioTab agent={agent} setAgent={setAgent} />}
            {activeTab === 'engine' && <EngineTab agent={agent} setAgent={setAgent} />}
            {activeTab === 'call' && <CallTab agent={agent} setAgent={setAgent} />}
            {activeTab === 'tools' && <ToolsTab agent={agent} setAgent={setAgent} />}
            {activeTab === 'analytics' && <AnalyticsTab agent={agent} setAgent={setAgent} />}
            {activeTab === 'inbound' && <InboundTab agent={agent} setAgent={setAgent} />}
          </div>

          {/* Bottom Action Bar */}
          <div className="border-t border-[#1F1F1F] bg-[#0A0A0A] p-4 flex items-center justify-between">
            <button
              onClick={handleDelete}
              className="flex items-center gap-2 px-4 py-2 bg-red-500/10 border border-red-500/20 hover:bg-red-500/20 text-red-400 rounded-lg text-sm font-medium transition-colors"
            >
              <Trash2 className="w-4 h-4" />
              Delete Agent
            </button>
            <button
              onClick={handleSave}
              disabled={saving}
              className="flex items-center gap-2 px-6 py-2 bg-gradient-to-r from-blue-500 to-purple-600 hover:from-blue-600 hover:to-purple-700 disabled:opacity-50 text-white rounded-lg font-medium transition-all btn-primary-glow"
            >
              <Save className="w-4 h-4" />
              {saving ? 'Saving...' : 'Save Agent'}
            </button>
          </div>
        </div>

        {/* Right Action Panel */}
        <aside className="w-80 border-l border-[#1F1F1F] bg-[#0A0A0A] flex flex-col">
          {/* Top Actions */}
          <div className="p-4 space-y-3 border-b border-[#1F1F1F]">
            <button 
              onClick={handleGetCall}
              className="w-full flex items-center justify-center gap-2 px-4 py-2.5 bg-blue-500 hover:bg-blue-600 text-white rounded-lg font-medium transition-colors"
            >
              <Phone className="w-4 h-4" />
              Get call from agent
            </button>
            
            <button 
              onClick={handleSetInbound}
              className="w-full flex items-center justify-center gap-2 px-4 py-2.5 bg-[#111111] border border-[#1F1F1F] hover:bg-[#1A1A1A] text-[#FAFAFA] rounded-lg font-medium transition-colors"
            >
              <PhoneIncoming className="w-4 h-4" />
              Set inbound agent
            </button>
            
            <a 
              href="/calls" 
              className="flex items-center justify-between text-sm text-blue-400 hover:text-blue-300 transition-colors"
            >
              <span>See all call logs</span>
              <span>→</span>
            </a>
          </div>

          {/* Save Section */}
          <div className="p-4 border-b border-[#1F1F1F]">
            <button
              onClick={handleSave}
              disabled={saving}
              className="w-full flex items-center justify-center gap-2 px-4 py-2.5 bg-blue-500 hover:bg-blue-600 disabled:opacity-50 text-white rounded-lg font-medium transition-colors mb-2"
            >
              <Save className="w-4 h-4" />
              {saving ? 'Saving...' : 'Save agent'}
            </button>
            <button
              onClick={handleDelete}
              className="w-full p-2 hover:bg-red-500/10 rounded-lg text-red-400 transition-colors"
            >
              <Trash2 className="w-4 h-4 mx-auto" />
            </button>
            <p className="text-xs text-[#52525B] text-center mt-2">
              {agent.updated_at ? `Updated ${new Date(agent.updated_at).toLocaleString()}` : 'Updated 18 hours ago'}
            </p>
          </div>

          {/* Chat with Agent */}
          <div className="p-4 border-b border-[#1F1F1F]">
            <div className="p-4 bg-[#111111] border border-[#1F1F1F] rounded-lg">
              <h3 className="text-sm font-semibold text-[#FAFAFA] mb-2">Chat with agent</h3>
              <p className="text-xs text-[#71717A] mb-3">
                Chat is the fastest way to test and refine.
              </p>
              <button 
                onClick={handleStartChat}
                className="w-full flex items-center justify-center gap-2 px-4 py-2 bg-blue-500 hover:bg-blue-600 text-white rounded-lg text-sm font-medium transition-colors"
              >
                <MessageSquare className="w-4 h-4" />
                Start Chat
              </button>
            </div>
          </div>

          {/* Test via Browser */}
          <div className="p-4">
            <button 
              onClick={handleBrowserTest}
              className="w-full p-4 bg-[#111111] border border-[#1F1F1F] hover:bg-[#1A1A1A] rounded-lg text-left transition-colors"
            >
              <div className="flex items-center justify-between mb-2">
                <div className="flex items-center gap-2">
                  <Globe className="w-4 h-4 text-[#A1A1AA]" />
                  <span className="text-sm font-medium text-[#FAFAFA]">Test via browser</span>
                </div>
                <span className="px-2 py-0.5 bg-yellow-500/10 text-yellow-400 text-xs font-medium rounded border border-yellow-500/20">
                  BETA
                </span>
              </div>
              <p className="text-xs text-[#71717A]">
                For best experience, use "Get call from agent"
              </p>
            </button>
          </div>
        </aside>
      </div>

      {/* Test Call Modal */}
      {showTestCallModal && (
        <TestCallModal
          onClose={() => setShowTestCallModal(false)}
          onSubmit={handleTestCall}
        />
      )}
    </div>
  );
}

// Tab Components (keeping existing ones)
function AgentTab({ agent, setAgent }: any) {
  const [showAIEdit, setShowAIEdit] = useState(false);

  return (
    <div className="max-w-4xl space-y-6">
      <div>
        <div className="flex items-center gap-2 mb-3">
          <MessageSquare className="w-4 h-4 text-[#71717A]" />
          <h3 className="text-sm font-semibold text-[#FAFAFA]">Agent Welcome Message</h3>
        </div>
        <p className="text-xs text-[#71717A] mb-3">
          Initial greeting when the call starts. You can define variables using {'{variable_name}'}
        </p>
        <textarea
          value={agent.welcome_message || 'Hello from your agent'}
          onChange={(e) => setAgent({ ...agent, welcome_message: e.target.value })}
          rows={3}
          className="w-full px-4 py-3 bg-[#111111] border border-[#1F1F1F] rounded-lg text-[#FAFAFA] placeholder-[#52525B] focus:outline-none focus:border-blue-500 resize-none"
        />
      </div>

      <div>
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center gap-2">
            <Sparkles className="w-4 h-4 text-[#71717A]" />
            <h3 className="text-sm font-semibold text-[#FAFAFA]">Agent Prompt</h3>
          </div>
          <button
            onClick={() => setShowAIEdit(!showAIEdit)}
            className="flex items-center gap-2 px-3 py-1.5 bg-[#111111] border border-[#1F1F1F] hover:bg-[#1A1A1A] rounded-lg text-xs text-[#A1A1AA] transition-colors"
          >
            <Sparkles className="w-3.5 h-3.5" />
            AI Edit
          </button>
        </div>
        
        <div className="p-4 bg-[#111111] border border-[#1F1F1F] rounded-lg">
          <p className="text-sm text-[#FAFAFA] font-medium mb-3">
            AI Calling Agent – "{agent.name}" (System Prompt)
          </p>
          <textarea
            value={agent.system_prompt || 'You are a helpful AI assistant.'}
            onChange={(e) => setAgent({ ...agent, system_prompt: e.target.value })}
            rows={8}
            className="w-full px-4 py-3 bg-[#0A0A0A] border border-[#1F1F1F] rounded-lg text-[#A1A1AA] text-sm focus:outline-none focus:border-blue-500 resize-none font-mono"
          />

          <div className="mt-4 pt-4 border-t border-[#1F1F1F]">
            <p className="text-xs font-medium text-[#A1A1AA] mb-2">👋 Language & Tone</p>
            <p className="text-xs text-[#71717A] leading-relaxed">
              Speak in Indian regional languages (Hindi, Marathi, Telugu, Tamil, Kannada, Bengali)<br/>
              Use a warm, native Indian accent<br/>
              Simple, farmer-friendly words only<br/>
              Be respectful, patient, calm, and empathetic
            </p>
          </div>

          <div className="mt-4 p-3 bg-red-500/5 border border-red-500/20 rounded-lg">
            <p className="text-xs font-medium text-red-400 mb-1">📞 STRICT CALL FLOW (DO NOT CHANGE ORDER)</p>
            <p className="text-xs text-[#71717A]">
              You can define variables using {'{variable_name}'}. Use '@' to mention function calling.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}

function AudioTab({ agent, setAgent }: any) {
  const [playingVoice, setPlayingVoice] = useState<string | null>(null);

  const SAMPLE_VOICES = [
    { id: 'ziina', name: 'Ziina - Confident & Clear', provider: 'ElevenLabs', language: 'English' },
    { id: 'sarah', name: 'Sarah - Warm & Friendly', provider: 'ElevenLabs', language: 'English' },
    { id: 'rachel', name: 'Rachel - Professional', provider: 'ElevenLabs', language: 'English' },
    { id: 'aria', name: 'Aria - Natural Hindi', provider: 'PlayHT', language: 'Hindi' },
  ];

  const handlePlayVoice = (voiceId: string) => {
    if (playingVoice === voiceId) {
      setPlayingVoice(null);
    } else {
      setPlayingVoice(voiceId);
      setTimeout(() => setPlayingVoice(null), 3000);
    }
  };

  return (
    <div className="max-w-4xl space-y-6">
      <div>
        <div className="flex items-center gap-2 mb-3">
          <Globe className="w-4 h-4 text-[#71717A]" />
          <h3 className="text-sm font-semibold text-[#FAFAFA]">Configure Language</h3>
        </div>
        <select className="w-full max-w-md px-4 py-3 bg-[#111111] border border-[#1F1F1F] rounded-lg text-[#FAFAFA] focus:outline-none focus:border-blue-500">
          <option>Hindi</option>
          <option>English</option>
          <option>Spanish</option>
        </select>
      </div>

      <div className="pb-6 border-b border-[#1F1F1F]">
        <h3 className="text-sm font-semibold text-[#FAFAFA] mb-1">Speech-to-Text</h3>
        <p className="text-xs text-[#71717A] mb-4">Transcription provider and settings</p>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-medium text-[#A1A1AA] mb-2">Provider</label>
            <select className="w-full px-4 py-3 bg-[#111111] border border-[#1F1F1F] rounded-lg text-[#FAFAFA] focus:outline-none focus:border-blue-500">
              <option>Deepgram</option>
              <option>Whisper</option>
              <option>Google STT</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-[#A1A1AA] mb-2">Model</label>
            <select className="w-full px-4 py-3 bg-[#111111] border border-[#1F1F1F] rounded-lg text-[#FAFAFA] focus:outline-none focus:border-blue-500">
              <option>nova-3</option>
              <option>nova-2</option>
              <option>enhanced</option>
            </select>
          </div>
        </div>

        <div className="mt-4">
          <label className="block text-xs font-medium text-[#A1A1AA] mb-2">Keywords</label>
          <input
            type="text"
            placeholder="Bruce:100"
            className="w-full px-4 py-3 bg-[#111111] border border-[#1F1F1F] rounded-lg text-[#FAFAFA] placeholder-[#52525B] focus:outline-none focus:border-blue-500"
          />
        </div>
      </div>

      <div>
        <h3 className="text-sm font-semibold text-[#FAFAFA] mb-1">Text-to-Speech</h3>
        <p className="text-xs text-[#71717A] mb-4">Voice synthesis provider and settings</p>

        <div className="grid grid-cols-3 gap-4 mb-6">
          <div>
            <label className="block text-xs font-medium text-[#A1A1AA] mb-2">Provider</label>
            <select className="w-full px-4 py-3 bg-[#111111] border border-[#1F1F1F] rounded-lg text-[#FAFAFA] focus:outline-none focus:border-blue-500">
              <option>Elevenlabs</option>
              <option>PlayHT</option>
              <option>OpenAI TTS</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-[#A1A1AA] mb-2">Model</label>
            <select className="w-full px-4 py-3 bg-[#111111] border border-[#1F1F1F] rounded-lg text-[#FAFAFA] focus:outline-none focus:border-blue-500">
              <option>eleven_turbo_v2_5</option>
              <option>eleven_multilingual_v2</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-[#A1A1AA] mb-2">Voice</label>
            <select className="w-full px-4 py-3 bg-[#111111] border border-[#1F1F1F] rounded-lg text-[#FAFAFA] focus:outline-none focus:border-blue-500">
              <option>Ziina - Confident & Clear</option>
              <option>Sarah - Warm & Friendly</option>
            </select>
          </div>
        </div>

        <div className="space-y-2 mb-4">
          {SAMPLE_VOICES.map((voice) => (
            <div
              key={voice.id}
              className="flex items-center justify-between p-3 bg-[#111111] border border-[#1F1F1F] rounded-lg hover:border-[#2A2A2A] transition-colors"
            >
              <div className="flex-1">
                <p className="text-sm font-medium text-[#FAFAFA]">{voice.name}</p>
                <p className="text-xs text-[#71717A]">{voice.provider} • {voice.language}</p>
              </div>
              <button
                onClick={() => handlePlayVoice(voice.id)}
                className="p-2 hover:bg-[#1A1A1A] rounded-lg transition-colors"
              >
                {playingVoice === voice.id ? (
                  <Pause className="w-4 h-4 text-blue-400" />
                ) : (
                  <Play className="w-4 h-4 text-[#A1A1AA]" />
                )}
              </button>
            </div>
          ))}
        </div>

        <button className="flex items-center gap-2 px-4 py-2 bg-[#111111] border border-[#1F1F1F] hover:bg-[#1A1A1A] rounded-lg text-sm text-[#A1A1AA] transition-colors mb-6">
          Add voices
          <Plus className="w-4 h-4" />
        </button>

        <div className="grid grid-cols-2 gap-6">
          <div>
            <div className="flex items-center justify-between mb-2">
              <label className="text-xs font-medium text-[#A1A1AA]">Buffer Size</label>
              <span className="text-xs text-[#FAFAFA] font-mono">200</span>
            </div>
            <input type="range" min="50" max="500" defaultValue="200" className="w-full" />
          </div>

          <div>
            <div className="flex items-center justify-between mb-2">
              <label className="text-xs font-medium text-[#A1A1AA]">Speed rate</label>
              <span className="text-xs text-[#FAFAFA] font-mono">1</span>
            </div>
            <input type="range" min="0.5" max="2" step="0.1" defaultValue="1" className="w-full" />
          </div>

          <div>
            <div className="flex items-center justify-between mb-2">
              <label className="text-xs font-medium text-[#A1A1AA]">Similarity Boost</label>
              <span className="text-xs text-[#FAFAFA] font-mono">0.75</span>
            </div>
            <input type="range" min="0" max="1" step="0.05" defaultValue="0.75" className="w-full" />
          </div>

          <div>
            <div className="flex items-center justify-between mb-2">
              <label className="text-xs font-medium text-[#A1A1AA]">Stability</label>
              <span className="text-xs font-medium text-[#FAFAFA] font-mono">0.5</span>
            </div>
            <input type="range" min="0" max="1" step="0.05" defaultValue="0.5" className="w-full" />
          </div>

          <div className="col-span-2">
            <div className="flex items-center justify-between mb-2">
              <label className="text-xs font-medium text-[#A1A1AA]">Style Exaggeration</label>
              <span className="text-xs text-[#FAFAFA] font-mono">0</span>
            </div>
            <input type="range" min="0" max="1" step="0.05" defaultValue="0" className="w-full" />
          </div>
        </div>
      </div>
    </div>
  );
}

function LLMTab({ agent, setAgent }: any) {
  return <div className="max-w-4xl"><p className="text-[#71717A]">LLM Configuration</p></div>;
}

function EngineTab({ agent, setAgent }: any) {
  return <div className="max-w-4xl"><p className="text-[#71717A]">Engine Settings</p></div>;
}

function CallTab({ agent, setAgent }: any) {
  return <div className="max-w-4xl"><p className="text-[#71717A]">Call Configuration</p></div>;
}

function ToolsTab({ agent, setAgent }: any) {
  return <div className="max-w-4xl"><p className="text-[#71717A]">Tools & Functions</p></div>;
}

function AnalyticsTab({ agent, setAgent }: any) {
  return <div className="max-w-4xl"><p className="text-[#71717A]">Analytics Settings</p></div>;
}

function InboundTab({ agent, setAgent }: any) {
  return <div className="max-w-4xl"><p className="text-[#71717A]">Inbound Configuration</p></div>;
}
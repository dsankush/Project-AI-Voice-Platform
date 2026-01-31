'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { GlassCard } from '@/components/ui/GlassCard';
import { agentsAPI } from '@/lib/api/agents';
import { providersAPI } from '@/lib/api/providers';
import { 
  ArrowLeft, 
  Sparkles, 
  Loader2, 
  Plus, 
  Info,
  MessageSquare,
  Globe,
  Play,
  Pause,
  Search
} from 'lucide-react';
import { toast } from 'sonner';

const LANGUAGES = [
  { code: 'en', name: 'English' },
  { code: 'hi', name: 'Hindi (हिंदी)' },
  { code: 'mr', name: 'Marathi (मराठी)' },
  { code: 'te', name: 'Telugu (తెలుగు)' },
  { code: 'ta', name: 'Tamil (தமிழ்)' },
  { code: 'kn', name: 'Kannada (ಕನ್ನಡ)' },
  { code: 'bn', name: 'Bengali (বাংলা)' },
  { code: 'gu', name: 'Gujarati (ગુજરાતી)' },
  { code: 'ml', name: 'Malayalam (മലയാളം)' },
  { code: 'pa', name: 'Punjabi (ਪੰਜਾਬੀ)' },
  { code: 'or', name: 'Odia (ଓଡ଼ିଆ)' },
  { code: 'as', name: 'Assamese (অসমীয়া)' },
  { code: 'es', name: 'Spanish' },
  { code: 'fr', name: 'French' },
];

const STT_PROVIDERS = [
  { id: 'deepgram', name: 'Deepgram' },
  { id: 'whisper', name: 'Whisper' },
  { id: 'google', name: 'Google STT' },
  { id: 'azure', name: 'Azure STT' },
];

const STT_MODELS: Record<string, string[]> = {
  deepgram: ['nova-3', 'nova-2', 'enhanced', 'base'],
  whisper: ['whisper-1', 'whisper-large-v3'],
  google: ['default', 'latest_long', 'latest_short'],
  azure: ['default'],
};

const TTS_PROVIDERS = [
  { id: '11labs', name: 'ElevenLabs' },
  { id: 'playht', name: 'PlayHT' },
  { id: 'openai', name: 'OpenAI TTS' },
  { id: 'azure', name: 'Azure TTS' },
];

const TTS_MODELS: Record<string, string[]> = {
  '11labs': ['eleven_turbo_v2_5', 'eleven_multilingual_v2', 'eleven_monolingual_v1'],
  playht: ['PlayHT2.0', 'PlayHT1.0'],
  openai: ['tts-1', 'tts-1-hd'],
  azure: ['default'],
};

type Tab = 'agent' | 'audio' | 'llm';

export default function CreateAgentPage() {
  const router = useRouter();
  const [activeTab, setActiveTab] = useState<Tab>('agent');
  const [loading, setLoading] = useState(false);
  const [voices, setVoices] = useState<any[]>([]);
  const [models, setModels] = useState<any[]>([]);
  const [loadingProviders, setLoadingProviders] = useState(true);
  const [playingVoice, setPlayingVoice] = useState<string | null>(null);
  const [allAgents, setAllAgents] = useState<any[]>([]);
  const [searchQuery, setSearchQuery] = useState('');
  
  const [formData, setFormData] = useState({
    name: '',
    description: '',
    welcome_message: '',
    system_prompt: '',
    language: 'en',
    
    // STT Configuration
    stt_provider: 'deepgram',
    stt_model: 'nova-3',
    stt_keywords: '',
    
    // TTS Configuration
    tts_provider: '11labs',
    tts_model: 'eleven_turbo_v2_5',
    voice_id: '',
    buffer_size: 200,
    speed_rate: 1.0,
    similarity_boost: 0.75,
    stability: 0.5,
    style_exaggeration: 0,
    
    // LLM Configuration
    llm_model: '',
  });

  useEffect(() => {
    loadProviders();
    loadAllAgents();
  }, []);

  const loadProviders = async () => {
    try {
      const [voicesRes, modelsRes] = await Promise.all([
        providersAPI.getVoices(),
        providersAPI.getModels()
      ]);
      
      setVoices(voicesRes.voices || []);
      setModels(modelsRes.models || []);
    } catch (error) {
      console.error('Failed to load providers:', error);
      toast.error('Failed to load voices and models');
    } finally {
      setLoadingProviders(false);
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

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!formData.name.trim()) {
      toast.error('Please enter an agent name');
      return;
    }
    
    if (!formData.voice_id) {
      toast.error('Please select a voice');
      return;
    }
    
    if (!formData.llm_model) {
      toast.error('Please select a model');
      return;
    }

    setLoading(true);
    
    try {
      const selectedVoice = voices.find(v => v.voice_id === formData.voice_id || v.name === formData.voice_id);
      const selectedModel = models.find(m => m.model_id === formData.llm_model);
      
      console.log('Selected Voice:', selectedVoice);
      console.log('Selected Model:', selectedModel);
      
      // Format data for OmniDimension API
      const agentData = {
        name: formData.name,
        description: formData.description,
        welcome_message: formData.welcome_message || 'Hello! How can I help you today?',
        context_breakdown: [
          {
            title: 'System Instructions',
            body: formData.system_prompt || 'You are a helpful AI assistant. You should be friendly, professional, and concise in your responses.'
          }
        ],
        // Send just the voice_id as a string in the voice object
        voice: {
          voice_id: formData.voice_id
        },
        // Send model with provider
        model: selectedModel ? {
          model_id: selectedModel.model_id,
          provider: selectedModel.provider || 'openai'
        } : {
          model_id: formData.llm_model,
          provider: 'openai'
        },
        // Audio settings
        language: formData.language,
      };

      console.log('Creating agent with data:', agentData);
      
      const response = await agentsAPI.create(agentData);
      
      toast.success('Agent created successfully!');
      router.push(`/agents/${response.db_id}/edit`);
    } catch (error: any) {
      console.error('Failed to create agent:', error);
      const errorMessage = error.response?.data?.detail || error.message || 'Failed to create agent';
      toast.error(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  const filteredVoices = voices.filter(v => 
    v.language?.toLowerCase().includes(formData.language.toLowerCase()) ||
    v.name?.toLowerCase().includes(formData.language.toLowerCase())
  );

  const filteredAgents = allAgents.filter(a => 
    a.name.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const handlePlayVoice = (voiceId: string) => {
    if (playingVoice === voiceId) {
      setPlayingVoice(null);
    } else {
      setPlayingVoice(voiceId);
      setTimeout(() => setPlayingVoice(null), 3000);
    }
  };

  const tabs = [
    { id: 'agent', name: 'Agent', icon: MessageSquare },
    { id: 'audio', name: 'Audio', icon: Globe },
    { id: 'llm', name: 'LLM', icon: Sparkles },
  ] as const;

  return (
    <div className="flex h-screen bg-[#0A0A0A]">
      {/* Left Sidebar - Agent List */}
      <aside className="w-80 border-r border-[#1F1F1F] flex flex-col bg-[#0A0A0A]">
        {/* Header */}
        <div className="p-6 border-b border-[#1F1F1F]">
          <h2 className="text-xl font-semibold text-[#FAFAFA] mb-4">Your Agents</h2>
          <div className="flex gap-2 mb-4">
            <button className="flex items-center gap-2 px-3 py-2 text-sm bg-[#111111] border border-[#1F1F1F] rounded-lg hover:bg-[#1A1A1A] text-[#A1A1AA]">
              <Plus className="w-4 h-4" />
              Import
            </button>
            <button className="flex items-center gap-2 px-3 py-2 text-sm bg-blue-500 rounded-lg text-white">
              <Plus className="w-4 h-4" />
              New Agent
            </button>
          </div>
          
          {/* Search */}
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

        {/* Agent List */}
        <div className="flex-1 overflow-y-auto p-3">
          {filteredAgents.map((agent) => (
            <button
              key={agent.id}
              onClick={() => router.push(`/agents/${agent.id}/edit`)}
              className="w-full text-left px-4 py-3 rounded-lg mb-2 hover:bg-[#111111] transition-all"
            >
              <p className="text-sm font-medium text-[#FAFAFA] truncate">{agent.name}</p>
              <p className="text-xs text-[#71717A] truncate">{agent.description || 'No description'}</p>
            </button>
          ))}
          
          {/* Creating indicator */}
          <div className="px-4 py-3 bg-[#111111] border border-blue-500/20 rounded-lg">
            <p className="text-sm font-medium text-blue-400 truncate">Creating new agent...</p>
            <p className="text-xs text-[#71717A]">Configure details on the right</p>
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <form onSubmit={handleSubmit} className="flex-1 flex flex-col overflow-hidden">
        {/* Top Bar - Agent Name */}
        <div className="border-b border-[#1F1F1F] bg-[#0A0A0A] p-6">
          <div className="mb-4">
            <input
              type="text"
              value={formData.name}
              onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              placeholder="New Agent Name"
              className="text-3xl font-semibold text-[#FAFAFA] bg-transparent border-none outline-none focus:ring-0 px-0 placeholder-[#52525B] w-full"
              required
            />
          </div>

          <div className="flex items-center gap-4 text-sm">
            <input
              type="text"
              value={formData.description}
              onChange={(e) => setFormData({ ...formData, description: e.target.value })}
              placeholder="Add description..."
              className="text-sm text-[#71717A] bg-transparent border-none outline-none focus:ring-0 px-0 placeholder-[#52525B]"
            />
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
                  type="button"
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
          {activeTab === 'agent' && (
            <div className="max-w-4xl space-y-6">
              {/* Welcome Message */}
              <div>
                <div className="flex items-center gap-2 mb-3">
                  <MessageSquare className="w-4 h-4 text-[#71717A]" />
                  <h3 className="text-sm font-semibold text-[#FAFAFA]">Agent Welcome Message</h3>
                </div>
                <p className="text-xs text-[#71717A] mb-3">
                  Initial greeting when the call starts. You can define variables using {'{variable_name}'}
                </p>
                <textarea
                  value={formData.welcome_message}
                  onChange={(e) => setFormData({ ...formData, welcome_message: e.target.value })}
                  rows={3}
                  placeholder="Hello! How can I help you today?"
                  className="w-full px-4 py-3 bg-[#111111] border border-[#1F1F1F] rounded-lg text-[#FAFAFA] placeholder-[#52525B] focus:outline-none focus:border-blue-500 resize-none"
                />
              </div>

              {/* Agent Prompt */}
              <div>
                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center gap-2">
                    <Sparkles className="w-4 h-4 text-[#71717A]" />
                    <h3 className="text-sm font-semibold text-[#FAFAFA]">Agent Prompt</h3>
                  </div>
                  <button
                    type="button"
                    className="flex items-center gap-2 px-3 py-1.5 bg-[#111111] border border-[#1F1F1F] hover:bg-[#1A1A1A] rounded-lg text-xs text-[#A1A1AA] transition-colors"
                  >
                    <Sparkles className="w-3.5 h-3.5" />
                    AI Edit
                  </button>
                </div>
                
                <div className="p-4 bg-[#111111] border border-[#1F1F1F] rounded-lg">
                  <p className="text-sm text-[#FAFAFA] font-medium mb-3">
                    AI Calling Agent – "{formData.name || 'New Agent'}" (System Prompt)
                  </p>
                  <textarea
                    value={formData.system_prompt}
                    onChange={(e) => setFormData({ ...formData, system_prompt: e.target.value })}
                    rows={10}
                    placeholder="You are a helpful AI assistant..."
                    className="w-full px-4 py-3 bg-[#0A0A0A] border border-[#1F1F1F] rounded-lg text-[#A1A1AA] text-sm focus:outline-none focus:border-blue-500 resize-none font-mono"
                  />

                  <div className="mt-4 pt-4 border-t border-[#1F1F1F]">
                    <p className="text-xs font-medium text-[#A1A1AA] mb-2">💡 Prompt Tips</p>
                    <ul className="text-xs text-[#71717A] space-y-1 leading-relaxed">
                      <li>• Define the agent's personality and tone</li>
                      <li>• Specify language preferences (e.g., "Speak in Hindi")</li>
                      <li>• Set behavioral guidelines</li>
                      <li>• Use {'{variable_name}'} for dynamic variables</li>
                    </ul>
                  </div>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'audio' && (
            <div className="max-w-4xl space-y-6">
              {/* Language Configuration */}
              <div>
                <div className="flex items-center gap-2 mb-3">
                  <Globe className="w-4 h-4 text-[#71717A]" />
                  <h3 className="text-sm font-semibold text-[#FAFAFA]">Configure Language</h3>
                </div>
                <select 
                  value={formData.language}
                  onChange={(e) => setFormData({ ...formData, language: e.target.value })}
                  className="w-full max-w-md px-4 py-3 bg-[#111111] border border-[#1F1F1F] rounded-lg text-[#FAFAFA] focus:outline-none focus:border-blue-500"
                >
                  {LANGUAGES.map((lang) => (
                    <option key={lang.code} value={lang.code}>{lang.name}</option>
                  ))}
                </select>
              </div>

              {/* Speech-to-Text */}
              <div className="pb-6 border-b border-[#1F1F1F]">
                <h3 className="text-sm font-semibold text-[#FAFAFA] mb-1">Speech-to-Text</h3>
                <p className="text-xs text-[#71717A] mb-4">Transcription provider and settings</p>

                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-xs font-medium text-[#A1A1AA] mb-2">Provider</label>
                    <select 
                      value={formData.stt_provider}
                      onChange={(e) => setFormData({ 
                        ...formData, 
                        stt_provider: e.target.value,
                        stt_model: (STT_MODELS[e.target.value] || ['default'])[0]
                      })}
                      className="w-full px-4 py-3 bg-[#111111] border border-[#1F1F1F] rounded-lg text-[#FAFAFA] focus:outline-none focus:border-blue-500"
                    >
                      {STT_PROVIDERS.map((provider) => (
                        <option key={provider.id} value={provider.id}>{provider.name}</option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="block text-xs font-medium text-[#A1A1AA] mb-2">Model</label>
                    <select 
                      value={formData.stt_model}
                      onChange={(e) => setFormData({ ...formData, stt_model: e.target.value })}
                      className="w-full px-4 py-3 bg-[#111111] border border-[#1F1F1F] rounded-lg text-[#FAFAFA] focus:outline-none focus:border-blue-500"
                    >
                      {(STT_MODELS[formData.stt_provider] || []).map((model) => (
                        <option key={model} value={model}>{model}</option>
                      ))}
                    </select>
                  </div>
                </div>

                <div className="mt-4">
                  <label className="flex items-center gap-2 text-xs font-medium text-[#A1A1AA] mb-2">
                    Keywords
                    <Info className="w-3.5 h-3.5 text-[#52525B]" />
                  </label>
                  <input
                    type="text"
                    value={formData.stt_keywords}
                    onChange={(e) => setFormData({ ...formData, stt_keywords: e.target.value })}
                    placeholder="Bruce:100"
                    className="w-full px-4 py-3 bg-[#111111] border border-[#1F1F1F] rounded-lg text-[#FAFAFA] placeholder-[#52525B] focus:outline-none focus:border-blue-500"
                  />
                </div>
              </div>

              {/* Text-to-Speech */}
              <div>
                <h3 className="text-sm font-semibold text-[#FAFAFA] mb-1">Text-to-Speech</h3>
                <p className="text-xs text-[#71717A] mb-4">Voice synthesis provider and settings</p>

                <div className="grid grid-cols-3 gap-4 mb-6">
                  <div>
                    <label className="block text-xs font-medium text-[#A1A1AA] mb-2">Provider</label>
                    <select 
                      value={formData.tts_provider}
                      onChange={(e) => setFormData({ 
                        ...formData, 
                        tts_provider: e.target.value,
                        tts_model: (TTS_MODELS[e.target.value] || ['default'])[0]
                      })}
                      className="w-full px-4 py-3 bg-[#111111] border border-[#1F1F1F] rounded-lg text-[#FAFAFA] focus:outline-none focus:border-blue-500"
                    >
                      {TTS_PROVIDERS.map((provider) => (
                        <option key={provider.id} value={provider.id}>{provider.name}</option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="block text-xs font-medium text-[#A1A1AA] mb-2">Model</label>
                    <select 
                      value={formData.tts_model}
                      onChange={(e) => setFormData({ ...formData, tts_model: e.target.value })}
                      className="w-full px-4 py-3 bg-[#111111] border border-[#1F1F1F] rounded-lg text-[#FAFAFA] focus:outline-none focus:border-blue-500"
                    >
                      {(TTS_MODELS[formData.tts_provider] || []).map((model) => (
                        <option key={model} value={model}>{model}</option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="block text-xs font-medium text-[#A1A1AA] mb-2">
                      Voice <span className="text-red-400">*</span>
                    </label>
                    <select
                      value={formData.voice_id}
                      onChange={(e) => setFormData({ ...formData, voice_id: e.target.value })}
                      className="w-full px-4 py-3 bg-[#111111] border border-[#1F1F1F] rounded-lg text-[#FAFAFA] focus:outline-none focus:border-blue-500"
                      required
                    >
                      <option value="">Select voice</option>
                      {loadingProviders ? (
                        <option>Loading...</option>
                      ) : (
                        filteredVoices.map((voice) => (
                          <option key={voice.voice_id} value={voice.voice_id}>
                            {voice.name}
                          </option>
                        ))
                      )}
                    </select>
                  </div>
                </div>

                {/* Voice Preview List */}
                <div className="space-y-2 mb-4">
                  {filteredVoices.slice(0, 4).map((voice) => (
                    <div
                      key={voice.voice_id}
                      className="flex items-center justify-between p-3 bg-[#111111] border border-[#1F1F1F] rounded-lg hover:border-[#2A2A2A] transition-colors"
                    >
                      <div className="flex-1">
                        <p className="text-sm font-medium text-[#FAFAFA]">{voice.name}</p>
                        <p className="text-xs text-[#71717A]">{voice.provider} • {voice.language}</p>
                      </div>
                      <button
                        type="button"
                        onClick={() => handlePlayVoice(voice.voice_id)}
                        className="p-2 hover:bg-[#1A1A1A] rounded-lg transition-colors"
                      >
                        {playingVoice === voice.voice_id ? (
                          <Pause className="w-4 h-4 text-blue-400" />
                        ) : (
                          <Play className="w-4 h-4 text-[#A1A1AA]" />
                        )}
                      </button>
                    </div>
                  ))}
                </div>

                {/* Add Voices Button */}
                <button
                  type="button"
                  className="flex items-center gap-2 px-4 py-2 bg-[#111111] border border-[#1F1F1F] hover:bg-[#1A1A1A] rounded-lg text-sm text-[#A1A1AA] transition-colors mb-6"
                >
                  Add voices
                  <Plus className="w-4 h-4" />
                </button>

                {/* Voice Settings */}
                <div className="grid grid-cols-2 gap-6">
                  <div>
                    <div className="flex items-center justify-between mb-2">
                      <label className="text-xs font-medium text-[#A1A1AA]">Buffer Size</label>
                      <span className="text-xs text-[#FAFAFA] font-mono">{formData.buffer_size}</span>
                    </div>
                    <input 
                      type="range" 
                      min="50" 
                      max="500" 
                      step="10"
                      value={formData.buffer_size}
                      onChange={(e) => setFormData({ ...formData, buffer_size: parseInt(e.target.value) })}
                      className="w-full" 
                    />
                  </div>

                  <div>
                    <div className="flex items-center justify-between mb-2">
                      <label className="text-xs font-medium text-[#A1A1AA]">Speed rate</label>
                      <span className="text-xs text-[#FAFAFA] font-mono">{formData.speed_rate.toFixed(1)}</span>
                    </div>
                    <input 
                      type="range" 
                      min="0.5" 
                      max="2" 
                      step="0.1" 
                      value={formData.speed_rate}
                      onChange={(e) => setFormData({ ...formData, speed_rate: parseFloat(e.target.value) })}
                      className="w-full" 
                    />
                  </div>

                  <div>
                    <div className="flex items-center justify-between mb-2">
                      <label className="text-xs font-medium text-[#A1A1AA]">Similarity Boost</label>
                      <span className="text-xs text-[#FAFAFA] font-mono">{formData.similarity_boost.toFixed(2)}</span>
                    </div>
                    <input 
                      type="range" 
                      min="0" 
                      max="1" 
                      step="0.05" 
                      value={formData.similarity_boost}
                      onChange={(e) => setFormData({ ...formData, similarity_boost: parseFloat(e.target.value) })}
                      className="w-full" 
                    />
                  </div>

                  <div>
                    <div className="flex items-center justify-between mb-2">
                      <label className="text-xs font-medium text-[#A1A1AA]">Stability</label>
                      <span className="text-xs text-[#FAFAFA] font-mono">{formData.stability.toFixed(2)}</span>
                    </div>
                    <input 
                      type="range" 
                      min="0" 
                      max="1" 
                      step="0.05" 
                      value={formData.stability}
                      onChange={(e) => setFormData({ ...formData, stability: parseFloat(e.target.value) })}
                      className="w-full" 
                    />
                  </div>

                  <div className="col-span-2">
                    <div className="flex items-center justify-between mb-2">
                      <label className="text-xs font-medium text-[#A1A1AA]">Style Exaggeration</label>
                      <span className="text-xs text-[#FAFAFA] font-mono">{formData.style_exaggeration.toFixed(2)}</span>
                    </div>
                    <input 
                      type="range" 
                      min="0" 
                      max="1" 
                      step="0.05" 
                      value={formData.style_exaggeration}
                      onChange={(e) => setFormData({ ...formData, style_exaggeration: parseFloat(e.target.value) })}
                      className="w-full" 
                    />
                  </div>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'llm' && (
            <div className="max-w-4xl space-y-6">
              <div>
                <h3 className="text-sm font-semibold text-[#FAFAFA] mb-1">AI Model Configuration</h3>
                <p className="text-xs text-[#71717A] mb-4">Select the language model that powers your agent</p>

                <div>
                  <label className="block text-xs font-medium text-[#A1A1AA] mb-2">
                    Select Model <span className="text-red-400">*</span>
                  </label>
                  {loadingProviders ? (
                    <div className="flex items-center justify-center py-12">
                      <Loader2 className="w-6 h-6 animate-spin text-blue-400" />
                    </div>
                  ) : (
                    <select
                      value={formData.llm_model}
                      onChange={(e) => setFormData({ ...formData, llm_model: e.target.value })}
                      className="w-full px-4 py-3 bg-[#111111] border border-[#1F1F1F] rounded-lg text-[#FAFAFA] focus:outline-none focus:border-blue-500"
                      required
                    >
                      <option value="">-- Select a model --</option>
                      {models.map((model) => (
                        <option key={model.model_id} value={model.model_id}>
                          {model.name} ({model.provider})
                        </option>
                      ))}
                    </select>
                  )}
                </div>

                <div className="mt-6 p-4 bg-[#111111] border border-[#1F1F1F] rounded-lg">
                  <p className="text-xs text-[#71717A] mb-2">💡 Model Selection Tips</p>
                  <ul className="text-xs text-[#71717A] space-y-1">
                    <li>• GPT-4 series: Best for complex reasoning</li>
                    <li>• Claude: Great for natural conversations</li>
                    <li>• Gemini: Excellent multilingual support</li>
                  </ul>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Bottom Action Bar */}
        <div className="border-t border-[#1F1F1F] bg-[#0A0A0A] p-4 flex items-center justify-between">
          <button
            type="button"
            onClick={() => router.push('/agents')}
            className="px-6 py-2 bg-[#111111] border border-[#1F1F1F] hover:bg-[#1A1A1A] text-[#FAFAFA] rounded-lg font-medium transition-colors"
          >
            Cancel
          </button>
          <button
            type="submit"
            disabled={loading || loadingProviders}
            className="flex items-center gap-2 px-6 py-2 bg-gradient-to-r from-blue-500 to-purple-600 hover:from-blue-600 hover:to-purple-700 disabled:opacity-50 text-white rounded-lg font-medium transition-all btn-primary-glow"
          >
            {loading ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                Creating...
              </>
            ) : (
              <>
                <Sparkles className="w-4 h-4" />
                Create Agent
              </>
            )}
          </button>
        </div>
      </form>
    </div>
  );
}
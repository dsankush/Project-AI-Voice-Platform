interface CostBarProps {
  transcriber: number;
  llm: number;
  voice: number;
  telephony: number;
  platform: number;
}

export function CostBar({ transcriber, llm, voice, telephony, platform }: CostBarProps) {
  const total = transcriber + llm + voice + telephony + platform;
  
  return (
    <div className="space-y-3">
      <div className="flex h-1.5 rounded-full overflow-hidden bg-[#1A1A1A]">
        <div 
          className="bg-emerald-500" 
          style={{ width: `${(transcriber/total)*100}%` }} 
          title={`Transcriber: $${transcriber.toFixed(3)}`}
        />
        <div 
          className="bg-blue-500" 
          style={{ width: `${(llm/total)*100}%` }} 
          title={`LLM: $${llm.toFixed(3)}`}
        />
        <div 
          className="bg-violet-500" 
          style={{ width: `${(voice/total)*100}%` }} 
          title={`Voice: $${voice.toFixed(3)}`}
        />
        <div 
          className="bg-orange-500" 
          style={{ width: `${(telephony/total)*100}%` }} 
          title={`Telephony: $${telephony.toFixed(3)}`}
        />
        <div 
          className="bg-pink-500" 
          style={{ width: `${(platform/total)*100}%` }} 
          title={`Platform: $${platform.toFixed(3)}`}
        />
      </div>
      <div className="flex flex-wrap gap-3 text-xs">
        <div className="flex items-center gap-1.5">
          <div className="w-2 h-2 rounded-full bg-emerald-500"></div>
          <span className="text-[#71717A]">STT</span>
          <span className="text-[#A1A1AA] font-medium">${transcriber.toFixed(3)}</span>
        </div>
        <div className="flex items-center gap-1.5">
          <div className="w-2 h-2 rounded-full bg-blue-500"></div>
          <span className="text-[#71717A]">LLM</span>
          <span className="text-[#A1A1AA] font-medium">${llm.toFixed(3)}</span>
        </div>
        <div className="flex items-center gap-1.5">
          <div className="w-2 h-2 rounded-full bg-violet-500"></div>
          <span className="text-[#71717A]">TTS</span>
          <span className="text-[#A1A1AA] font-medium">${voice.toFixed(3)}</span>
        </div>
        <div className="flex items-center gap-1.5">
          <div className="w-2 h-2 rounded-full bg-orange-500"></div>
          <span className="text-[#71717A]">Tel</span>
          <span className="text-[#A1A1AA] font-medium">${telephony.toFixed(3)}</span>
        </div>
        <div className="flex items-center gap-1.5">
          <div className="w-2 h-2 rounded-full bg-pink-500"></div>
          <span className="text-[#71717A]">Platform</span>
          <span className="text-[#A1A1AA] font-medium">${platform.toFixed(3)}</span>
        </div>
      </div>
    </div>
  );
}
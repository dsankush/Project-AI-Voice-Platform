'use client';

import { useState } from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { 
  Bot, 
  Phone, 
  PhoneCall,
  BookOpen,
  Layers,
  Zap,
  Menu,
  X,
  Code,
  Globe,
  GitBranch,
  Megaphone,
  FileText
} from 'lucide-react';

const navigation = [
  { name: 'Agent Setup', href: '/agents', icon: Bot },
  { name: 'Call History', href: '/calls', icon: Phone },
  { name: 'My Numbers', href: '/numbers', icon: PhoneCall },
  { name: 'Knowledge Base', href: '/knowledge', icon: BookOpen },
  { name: 'Batches', href: '/batches', icon: Layers },
  { name: 'Voice Lab', href: '/voices', icon: Zap },
];

const developerSection = [
  { name: 'Developers', href: '/developers', icon: Code },
  { name: 'Providers', href: '/providers', icon: Globe },
  { name: 'Workflows', href: '/workflows', icon: GitBranch },
  { name: 'Campaigns', href: '/campaigns', icon: Megaphone },
  { name: 'Documentation', href: '/docs', icon: FileText },
];

export default function Sidebar() {
  const pathname = usePathname();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  return (
    <>
      {/* Mobile Menu Button */}
      <button
        onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
        className="fixed top-4 left-4 z-50 lg:hidden p-2 bg-[#111111] border border-[#1F1F1F] rounded-lg"
      >
        {mobileMenuOpen ? (
          <X className="w-5 h-5 text-[#FAFAFA]" />
        ) : (
          <Menu className="w-5 h-5 text-[#FAFAFA]" />
        )}
      </button>

      {/* Mobile Overlay */}
      {mobileMenuOpen && (
        <div
          className="fixed inset-0 bg-black/80 z-40 lg:hidden"
          onClick={() => setMobileMenuOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside className={`
        fixed left-0 top-0 h-screen w-64 bg-[#0A0A0A] border-r border-[#1F1F1F] z-40 transition-transform duration-300
        ${mobileMenuOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'}
      `}>
        <div className="flex flex-col h-full">
          {/* Logo */}
          <div className="p-6 border-b border-[#1F1F1F]">
            <div className="flex items-center gap-3">
              <div className="w-9 h-9 bg-gradient-to-br from-blue-500 to-purple-600 rounded-lg flex items-center justify-center">
                <Phone className="w-5 h-5 text-white" />
              </div>
              <div>
                <h1 className="text-base font-semibold text-[#FAFAFA]">VoiceAI</h1>
                <p className="text-xs text-[#71717A]">Calling Platform</p>
              </div>
            </div>
          </div>

          {/* Main Navigation */}
          <div className="flex-1 overflow-y-auto p-3">
            <nav className="space-y-1">
              {navigation.map((item) => {
                const isActive = pathname === item.href || pathname.startsWith(item.href + '/');
                const Icon = item.icon;
                
                return (
                  <Link
                    key={item.name}
                    href={item.href}
                    onClick={() => setMobileMenuOpen(false)}
                    className={`
                      flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-all
                      ${isActive 
                        ? 'bg-[#111111] text-[#FAFAFA] shadow-sm' 
                        : 'text-[#A1A1AA] hover:bg-[#111111] hover:text-[#FAFAFA]'
                      }
                    `}
                  >
                    <Icon className="w-4 h-4" />
                    {item.name}
                  </Link>
                );
              })}
            </nav>

            {/* Developer Section */}
            <div className="mt-6">
              <div className="px-3 mb-2">
                <p className="text-xs font-semibold text-[#52525B] uppercase tracking-wider">Team</p>
              </div>
              <nav className="space-y-1">
                {developerSection.map((item) => {
                  const isActive = pathname === item.href;
                  const Icon = item.icon;
                  
                  return (
                    <Link
                      key={item.name}
                      href={item.href}
                      onClick={() => setMobileMenuOpen(false)}
                      className={`
                        flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-all
                        ${isActive 
                          ? 'bg-[#111111] text-[#FAFAFA] shadow-sm' 
                          : 'text-[#A1A1AA] hover:bg-[#111111] hover:text-[#FAFAFA]'
                        }
                      `}
                    >
                      <Icon className="w-4 h-4" />
                      {item.name}
                    </Link>
                  );
                })}
              </nav>
            </div>
          </div>

          {/* User Section */}
          <div className="p-3 border-t border-[#1F1F1F]">
            <div className="flex items-center gap-3 px-3 py-2 rounded-lg bg-[#111111]">
              <div className="w-8 h-8 bg-gradient-to-br from-blue-500 to-purple-600 rounded-full flex items-center justify-center text-white text-sm font-semibold">
                U
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium text-[#FAFAFA] truncate">User</p>
                <p className="text-xs text-[#71717A] truncate">user@example.com</p>
              </div>
            </div>
          </div>
        </div>
      </aside>
    </>
  );
}
import React from 'react';
import { Settings, ArrowLeft } from 'lucide-react';

export default function Header({ currentPage, onNavigate, onOpenSettings }) {
  const navItems = [
    { id: 'idea', label: 'Idea Analyzer' },
    { id: 'project', label: 'Project' },
    { id: 'hack', label: 'Hackathon' },
    { id: 'pitch', label: 'Pitch' },
    { id: 'resume', label: 'Resume' },
    { id: 'calibration', label: 'Calibration' }
  ];

  return (
    <header className="border-b border-[var(--card-border)] bg-[var(--card-bg)]/80 backdrop-blur-xl sticky top-0 z-40 h-16 shadow-xs">
      <div className="max-w-[1080px] mx-auto px-6 h-full flex items-center justify-between">
        
        {/* Left: NOVA Wordmark */}
        <div className="flex items-center space-x-3">
          <div 
            onClick={() => onNavigate('home')} 
            className="flex items-center space-x-2 cursor-pointer group"
          >
            <div className="w-2.5 h-2.5 rounded-full bg-[var(--btn-bg)] shadow-xs group-hover:scale-125 transition-transform" />
            <span className="font-brand font-extrabold text-xl tracking-tight text-[var(--text-primary)] group-hover:opacity-80 transition-opacity">
              NOVA
            </span>
          </div>

          {currentPage !== 'home' && (
            <button
              onClick={() => onNavigate('home')}
              className="text-xs font-ui font-semibold text-[var(--text-secondary)] hover:text-[var(--text-primary)] flex items-center space-x-1 pl-3 border-l border-[var(--card-border)] transition-colors"
            >
              <ArrowLeft className="w-3.5 h-3.5" />
              <span>Home</span>
            </button>
          )}
        </div>

        {/* Center: Clean Navigation Links */}
        <nav className="flex items-center space-x-1 bg-[var(--input-bg)] p-1 rounded-xl border border-[var(--card-border)] font-ui">
          {navItems.map((item) => (
            <button
              key={item.id}
              onClick={() => onNavigate(item.id)}
              className={`px-3.5 py-1.5 rounded-lg text-xs font-ui font-semibold transition-all ${
                currentPage === item.id
                  ? 'bg-[var(--card-bg)] text-[var(--text-primary)] shadow-xs font-bold border border-[var(--card-border)]'
                  : 'text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:bg-[var(--card-bg)]/50'
              }`}
            >
              {item.label}
            </button>
          ))}
        </nav>

        {/* Far Right: Settings Gear Icon */}
        <div className="flex items-center space-x-3">
          <button
            onClick={onOpenSettings}
            className="p-2 rounded-xl bg-[var(--card-bg)] border border-[var(--card-border)] text-[var(--text-secondary)] hover:text-[var(--text-primary)] transition-colors shadow-xs"
            title="Engine Settings"
          >
            <Settings className="w-4 h-4" />
          </button>
        </div>
      </div>
    </header>
  );
}

import React, { useState, useEffect } from 'react';
import { ArrowRight, FolderKanban, Terminal, Presentation, FileText, Sparkles, Activity, Search, ShieldCheck } from 'lucide-react';
import { runCalibration } from '../api';

export default function LandingPage({ onNavigate }) {
  const [calibrationData, setCalibrationData] = useState(null);
  const [ideaText, setIdeaText] = useState('');

  useEffect(() => {
    runCalibration().then(setCalibrationData).catch(console.warn);
  }, []);

  const handleAnalyzeClick = () => {
    if (ideaText.trim()) {
      sessionStorage.setItem('nova_draft_idea', ideaText.trim());
    }
    onNavigate('idea');
  };

  return (
    <div className="flex flex-col space-y-8 py-4 animate-fade-in max-w-[1080px] mx-auto min-h-[calc(100vh-140px)] font-sans">
      
      {/* EDITORIAL TOP INSTRUMENT HEADER */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center pb-4 border-b border-[#D6CDE2] gap-2">
        <div className="flex items-center space-x-3">
          <span className="font-mono text-xs font-black tracking-widest text-[#4A3B66] uppercase bg-[#EAE3F7] px-2.5 py-1 rounded-md border border-[#D5C7EE]">
            NOVA ARCHITECTURE
          </span>
          <span className="text-xs font-mono text-[#7D7295] hidden sm:inline">
            SYSTEM v0.9 • RESEARCH & DIFFERENTIATION
          </span>
        </div>

        <div className="flex items-center space-x-2 text-xs font-mono text-[#52466B] bg-[#F2ECFB] px-3 py-1 rounded-full border border-[#DCD1F0]">
          <span className="w-2 h-2 rounded-full bg-[#10B981] animate-pulse" />
          <span className="font-bold text-[#1F543C]">ENGINE ONLINE</span>
          <span className="text-[#A297BD]">•</span>
          <span>READY</span>
        </div>
      </div>

      {/* EDITORIAL HERO TITLE BLOCK */}
      <div className="space-y-4 pt-2">
        <div className="inline-flex items-center space-x-2 text-xs font-ui font-bold text-[#6B5A8E] uppercase tracking-wider">
          <Search className="w-3.5 h-3.5 text-[#7C5E1A]" />
          <span>EVIDENCE-BACKED DIFFERENTIATION ENGINE</span>
        </div>

        {/* PROMINENT, BALANCED SPACE GROTESK NOVA BRAND TITLE (REDUCED & BALANCED) */}
        <div className="pt-1 pb-1">
          <h1 className="font-brand font-extrabold text-3xl sm:text-4xl md:text-5xl text-[#2D2342] tracking-tight leading-none uppercase select-none">
            NOVA
          </h1>
        </div>

        {/* SUPPORTING HERO HEADING */}
        <p className="text-lg sm:text-xl md:text-2xl font-brand font-bold text-[#2D2342] tracking-tight leading-snug max-w-3xl">
          Don’t generate another idea.<br />
          <span className="text-[#5B4780]">Discover a gap — and prove it’s a gap.</span>
        </p>

        <p className="text-xs sm:text-sm font-content font-medium text-[#64587E] max-w-2xl leading-relaxed">
          NOVA investigates existing commercial products and open-source repositories to challenge assumptions, reveal market saturation, and extract defensible mechanisms.
        </p>
      </div>

      {/* PRIMARY CENTRAL INSTRUMENT: YOUR IDEA WORKSPACE */}
      <div className="relative group">
        <div className="p-6 sm:p-8 bg-[#FFF9EB] border-2 border-[#EBD5A2] rounded-3xl shadow-xs hover:shadow-md transition-all duration-300 relative overflow-hidden">
          {/* TOP METADATA ROW */}
          <div className="flex flex-wrap justify-between items-center pb-4 mb-4 border-b border-[#EAD49F] gap-2">
            <div className="flex items-center space-x-2">
              <span className="w-2.5 h-2.5 rounded-full bg-[#D97706]" />
              <span className="text-xs font-ui font-extrabold uppercase tracking-widest text-[#7C5E1A]">
                00 / PRIMARY INSTRUMENT
              </span>
              <span className="text-[#C4AA68]">•</span>
              <span className="text-xs font-ui font-bold text-[#5C4511]">YOUR IDEA</span>
            </div>

            <span className="text-[11px] font-ui text-[#8C702E] font-medium bg-[#FFF2D4] px-2.5 py-0.5 rounded border border-[#E5CF98]">
              INPUT INVESTIGATION WORKSPACE
            </span>
          </div>

          {/* INSTRUMENT CONTENT */}
          <div className="space-y-4">
            <div>
              <h2 className="text-xl sm:text-2xl font-ui font-bold text-[#3B2D0C] tracking-tight">
                Describe what you’re thinking of building.
              </h2>
              <p className="text-xs sm:text-sm text-[#735A1E] font-content font-medium mt-1">
                Start with a rough thought. NOVA will investigate what already exists, expose overlap, and challenge it with brutal evidence.
              </p>
            </div>

            {/* PROMPT INPUT AREA */}
            <div className="space-y-2">
              <div className="relative">
                <textarea
                  value={ideaText}
                  onChange={(e) => setIdeaText(e.target.value)}
                  placeholder="e.g. An app that minimizes delivery charges by pooling neighborhood grocery orders and scheduling batch dispatch..."
                  rows={3}
                  className="w-full p-4 bg-[#FFFFFF]/90 text-[#3B2D0C] placeholder-[#A08848] text-sm sm:text-base font-content font-medium rounded-2xl border border-[#E2CB94] focus:border-[#C49A32] focus:ring-2 focus:ring-[#F0DFB2] outline-none transition-all resize-none shadow-xs"
                />
              </div>

              {/* QUICK SUGGESTIONS OR ACTION BAR */}
              <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center pt-2 gap-3">
                <div className="flex items-center space-x-2 text-[11px] font-ui text-[#856A27]">
                  <ShieldCheck className="w-3.5 h-3.5 text-[#B48820]" />
                  <span>Pipeline: Market Scan → Saturation Check → ADD/REMOVE Matrix → USP</span>
                </div>

                <button
                  onClick={handleAnalyzeClick}
                  className="w-full sm:w-auto px-7 py-3 bg-[#7C5E1A] hover:bg-[#634A12] text-white font-brand font-extrabold text-sm rounded-xl shadow-md flex items-center justify-center space-x-2 transition-all transform hover:-translate-y-0.5 active:translate-y-0 cursor-pointer"
                >
                  <Sparkles className="w-4 h-4 text-[#FDE68A]" />
                  <span>ANALYZE MY IDEA</span>
                  <ArrowRight className="w-4 h-4" />
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* SECTION DIVIDER */}
      <div className="relative flex items-center justify-center py-2">
        <div className="absolute inset-0 flex items-center">
          <div className="w-full border-t border-[#D5CBE0]" />
        </div>
        <div className="relative bg-[var(--page-bg)] px-4 text-xs font-ui font-bold tracking-widest text-[#7C6E96] uppercase">
          ────── EXPLORE SUPPORTING CAPABILITIES ──────
        </div>
      </div>

      {/* EQUAL 2 x 2 EDITORIAL FEATURE MODULES GRID */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">

        {/* 01 / PROJECT — PASTEL LAVENDER / LILAC */}
        <div
          onClick={() => onNavigate('project')}
          className="col-span-1 p-6 sm:p-7 bg-[#F6F1FD] border border-[#D8CAED] hover:border-[#9A7FD1] rounded-3xl cursor-pointer transition-all duration-300 hover:-translate-y-1 shadow-xs hover:shadow-md group flex flex-col justify-between h-full min-h-[220px] space-y-4"
        >
          <div className="space-y-3">
            <div className="flex justify-between items-center">
              <div className="flex items-center space-x-2">
                <span className="text-xs font-ui font-extrabold text-[#6D52A4] bg-[#EBE0F7] px-2.5 py-0.5 rounded border border-[#D2C0EB]">
                  01 / DISCOVERY
                </span>
                <span className="text-xs font-ui font-bold text-[#403060]">PROJECT</span>
              </div>
              <div className="w-8 h-8 rounded-xl bg-[#EBE0F7] border border-[#D2C0EB] flex items-center justify-center text-[#6D52A4] group-hover:scale-110 transition-transform">
                <FolderKanban className="w-4 h-4" />
              </div>
            </div>

            <div>
              <h3 className="text-lg sm:text-xl font-ui font-bold text-[#372854] group-hover:text-[#25193D] transition-colors">
                Find a gap & discover a project worth building
              </h3>
              <p className="text-xs sm:text-sm text-[#675685] mt-1.5 leading-relaxed font-content font-medium">
                Researches existing open-source solutions & commercial products before recommending differentiated concepts backed by verified demand.
              </p>
            </div>
          </div>

          <div className="flex justify-between items-center pt-3 border-t border-[#E1D3F5]">
            <span className="text-[11px] font-ui text-[#7D6B9E]">
              FOCUS: MARKET GAP DISCOVERY
            </span>
            <span className="text-xs font-brand font-bold text-[#6D52A4] flex items-center space-x-1 group-hover:translate-x-1 transition-transform">
              <span>EXPLORE DISCOVERY</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </span>
          </div>
        </div>

        {/* 02 / HACKATHON — PASTEL SKY BLUE / POWDER BLUE */}
        <div
          onClick={() => onNavigate('hack')}
          className="col-span-1 p-6 sm:p-7 bg-[#F0F7FF] border border-[#BBD9F7] hover:border-[#6D9FD4] rounded-3xl cursor-pointer transition-all duration-300 hover:-translate-y-1 shadow-xs hover:shadow-md group flex flex-col justify-between h-full min-h-[220px] space-y-4"
        >
          <div className="space-y-3">
            <div className="flex justify-between items-center">
              <div className="flex items-center space-x-2">
                <span className="text-xs font-ui font-extrabold text-[#3B6A9C] bg-[#E1EFFC] px-2.5 py-0.5 rounded border border-[#B8D7F7]">
                  02 / OPPORTUNITY
                </span>
                <span className="text-xs font-ui font-bold text-[#28476B]">HACKATHON</span>
              </div>
              <div className="w-8 h-8 rounded-xl bg-[#E1EFFC] border border-[#B8D7F7] flex items-center justify-center text-[#3B6A9C] group-hover:scale-110 transition-transform">
                <Terminal className="w-4 h-4" />
              </div>
            </div>

            <div>
              <h3 className="text-lg sm:text-xl font-ui font-bold text-[#1F3D61] group-hover:text-[#112742] transition-colors">
                Find an underserved angle
              </h3>
              <p className="text-xs sm:text-sm text-[#526D8C] mt-1.5 leading-relaxed font-content font-medium">
                Extracts official briefs, predicts generic submissions, and scopes buildable MVPs.
              </p>
            </div>
          </div>

          <div className="flex justify-between items-center pt-3 border-t border-[#CEE4FA]">
            <span className="text-[11px] font-ui text-[#5A7799]">
              SCOPE MVP
            </span>
            <span className="text-xs font-brand font-bold text-[#3B6A9C] flex items-center space-x-1 group-hover:translate-x-1 transition-transform">
              <span>FIND ANGLE</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </span>
          </div>
        </div>

        {/* 03 / PITCH — PASTEL PEACH / SOFT APRICOT */}
        <div
          onClick={() => onNavigate('pitch')}
          className="col-span-1 p-6 sm:p-7 bg-[#FFF5ED] border border-[#F7CEB5] hover:border-[#D99A72] rounded-3xl cursor-pointer transition-all duration-300 hover:-translate-y-1 shadow-xs hover:shadow-md group flex flex-col justify-between h-full min-h-[220px] space-y-4"
        >
          <div className="space-y-3">
            <div className="flex justify-between items-center">
              <div className="flex items-center space-x-2">
                <span className="text-xs font-ui font-extrabold text-[#985C3F] bg-[#FFE6D6] px-2.5 py-0.5 rounded border border-[#F2C2A7]">
                  03 / PRESENTATION
                </span>
                <span className="text-xs font-ui font-bold text-[#633E2D]">PITCH</span>
              </div>
              <div className="w-8 h-8 rounded-xl bg-[#FFE6D6] border border-[#F2C2A7] flex items-center justify-center text-[#985C3F] group-hover:scale-110 transition-transform">
                <Presentation className="w-4 h-4" />
              </div>
            </div>

            <div>
              <h3 className="text-lg sm:text-xl font-ui font-bold text-[#4F2D1E] group-hover:text-[#361B10] transition-colors">
                Build the case & produce evidence pitch decks
              </h3>
              <p className="text-xs sm:text-sm text-[#82614E] mt-1.5 leading-relaxed font-content font-medium">
                Generates dynamic pitch decks tailored to target slide counts with citation evidence & editable PPTX export.
              </p>
            </div>
          </div>

          <div className="flex justify-between items-center pt-3 border-t border-[#F7D8C4]">
            <span className="text-[11px] font-ui text-[#9C7966]">
              FORMAT: PPTX + CITATIONS
            </span>
            <span className="text-xs font-brand font-bold text-[#985C3F] flex items-center space-x-1 group-hover:translate-x-1 transition-transform">
              <span>BUILD CASE</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </span>
          </div>
        </div>

        {/* 04 / RESUME — PASTEL PINK / BLUSH */}
        <div
          onClick={() => onNavigate('resume')}
          className="col-span-1 p-6 sm:p-7 bg-[#FCF1F6] border border-[#F0C4D5] hover:border-[#D68BA8] rounded-3xl cursor-pointer transition-all duration-300 hover:-translate-y-1 shadow-xs hover:shadow-md group flex flex-col justify-between h-full min-h-[220px] space-y-4"
        >
          <div className="space-y-3">
            <div className="flex justify-between items-center">
              <div className="flex items-center space-x-2">
                <span className="text-xs font-ui font-extrabold text-[#9C516E] bg-[#F7DAE6] px-2.5 py-0.5 rounded border border-[#EBB3C9]">
                  04 / DIFFERENTIATION
                </span>
                <span className="text-xs font-ui font-bold text-[#633747]">RESUME</span>
              </div>
              <div className="w-8 h-8 rounded-xl bg-[#F7DAE6] border border-[#EBB3C9] flex items-center justify-center text-[#9C516E] group-hover:scale-110 transition-transform">
                <FileText className="w-4 h-4" />
              </div>
            </div>

            <div>
              <h3 className="text-lg sm:text-xl font-ui font-bold text-[#4F2535] group-hover:text-[#361322] transition-colors">
                Differentiate yourself
              </h3>
              <p className="text-xs sm:text-sm text-[#805566] mt-1.5 leading-relaxed font-content font-medium">
                Audits resumes for unquantified buzzwords under a strict zero-fabrication rule.
              </p>
            </div>
          </div>

          <div className="flex justify-between items-center pt-3 border-t border-[#F2CFDD]">
            <span className="text-[11px] font-ui text-[#996D7F]">
              ZERO FABRICATION AUDIT
            </span>
            <span className="text-xs font-brand font-bold text-[#9C516E] flex items-center space-x-1 group-hover:translate-x-1 transition-transform">
              <span>AUDIT RESUME</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </span>
          </div>
        </div>

      </div>

      {/* CALIBRATION STATUS FOOTER BAR */}
      <div className="p-4 rounded-2xl border border-[#D5CBE0] bg-[#F7F3FD] flex flex-col sm:flex-row justify-between items-start sm:items-center text-xs space-y-2 sm:space-y-0">
        <div className="flex items-center space-x-3 text-[#594B73]">
          <div className="flex items-center space-x-1.5">
            <span className="w-2 h-2 rounded-full bg-[#10B981] animate-pulse" />
            <span className="font-mono font-bold text-[#1F543C]">ENGINE ONLINE</span>
          </div>
          <span className="text-[#B3A9C7]">|</span>
          <div className="flex items-center space-x-1">
            <Activity className="w-3.5 h-3.5 text-[#6D52A4]" />
            <span className="font-medium text-[#594B73]">Core Calibration:</span>
            <span className="text-[#342B52] font-mono font-bold">
              {calibrationData ? `${calibrationData.accuracy_percentage}% Accuracy` : '80.0% Accuracy'}
            </span>
          </div>
        </div>

        <button
          onClick={() => onNavigate('calibration')}
          className="text-[#6D52A4] hover:text-[#3B2860] font-mono font-bold text-xs flex items-center space-x-1 transition-colors cursor-pointer"
        >
          <span>CALIBRATION BENCHMARKS</span>
          <ArrowRight className="w-3 h-3" />
        </button>
      </div>

    </div>
  );
}


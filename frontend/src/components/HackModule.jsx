import React, { useState } from 'react';
import { Terminal, ArrowLeft, ArrowRight, Clock, FileText, Layers } from 'lucide-react';
import { processHack } from '../api';

export default function HackModule({ onNavigate, onSelectWorkspace }) {
  const [mode, setMode] = useState('paste');
  const [problemText, setProblemText] = useState(
    "Disaster Relief Response Optimization: Build an intelligent dispatch system that helps emergency services prioritize victim requests during catastrophic flooding when power grid cellular towers are down."
  );
  const [domain, setDomain] = useState('AI');
  const [constraints, setConstraints] = useState({
    team_size: '3 members',
    time_available: '24 hours',
    skills: 'Python, React, WebSockets',
    hardware: 'Standard Laptop',
    apis: 'Open emergency maps, Twilio',
    prototype_required: 'Yes'
  });

  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (loading) return;

    setLoading(true);

    try {
      const data = await processHack({
        mode,
        problem_text: problemText,
        domain,
        constraints
      });
      setResults(data);
    } catch (err) {
      const detail = err.response?.data?.detail || err.message;
      alert("Hackathon Pipeline Error: " + (typeof detail === 'string' ? detail : JSON.stringify(detail)));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-8 animate-fade-in max-w-[1140px] mx-auto py-4">
      {/* HEADER & HERO */}
      <div className="text-center space-y-2 max-w-2xl mx-auto">
        <button
          onClick={() => onNavigate('home')}
          className="text-xs font-ui font-semibold text-[var(--text-secondary)] hover:text-[var(--text-primary)] inline-flex items-center space-x-1 mb-1 transition-colors"
        >
          <ArrowLeft className="w-3.5 h-3.5" />
          <span>Back to Home</span>
        </button>

        <h1 className="text-3xl font-brand font-extrabold text-[var(--text-primary)] tracking-tight">
          NOVA HACKATHON
        </h1>
        <p className="text-xs sm:text-sm text-[var(--text-secondary)] font-content font-medium">
          Find the angle other teams are likely to miss.
        </p>
      </div>

      {/* CENTERED FORM CARD */}
      {!loading && !results && (
        <div className="glass-panel p-8 space-y-6 max-w-2xl mx-auto shadow-xs">
          {/* TWO SEPARATE SELECTABLE MODE CARDS */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div
              onClick={() => setMode('paste')}
              className={`p-5 rounded-2xl border cursor-pointer transition-all ${
                mode === 'paste'
                  ? 'bg-[var(--card-bg)] border-[var(--btn-bg)] shadow-sm'
                  : 'bg-[var(--input-bg)] border-[var(--card-border)] hover:border-[var(--btn-bg)]'
              }`}
            >
              <div className="flex items-center justify-between mb-2">
                <span className="font-ui font-extrabold text-sm text-[var(--text-primary)]">PASTE CHALLENGE</span>
                <FileText className={`w-4 h-4 ${mode === 'paste' ? 'text-[var(--btn-bg)]' : 'text-[var(--text-muted)]'}`} />
              </div>
              <p className="text-xs font-content text-[var(--text-secondary)] font-medium">Paste official hackathon challenge prompt or problem statement text.</p>
            </div>

            <div
              onClick={() => setMode('open')}
              className={`p-5 rounded-2xl border cursor-pointer transition-all ${
                mode === 'open'
                  ? 'bg-[var(--card-bg)] border-[var(--btn-bg)] shadow-sm'
                  : 'bg-[var(--input-bg)] border-[var(--card-border)] hover:border-[var(--btn-bg)]'
              }`}
            >
              <div className="flex items-center justify-between mb-2">
                <span className="font-ui font-extrabold text-sm text-[var(--text-primary)]">OPEN DOMAIN</span>
                <Layers className={`w-4 h-4 ${mode === 'open' ? 'text-[var(--btn-bg)]' : 'text-[var(--text-muted)]'}`} />
              </div>
              <p className="text-xs font-content text-[var(--text-secondary)] font-medium">Explore an underserved angle in a specific domain.</p>
            </div>
          </div>

          <form onSubmit={handleSubmit} className="space-y-5">
            {mode === 'paste' ? (
              <div>
                <label className="block text-xs font-ui font-bold text-[var(--text-primary)] uppercase tracking-wider mb-2">
                  Official Hackathon Problem Statement
                </label>
                <textarea
                  rows={4}
                  value={problemText}
                  onChange={(e) => setProblemText(e.target.value)}
                  placeholder="Paste official challenge prompt..."
                  required
                  className="font-content"
                />
              </div>
            ) : (
              <div>
                <label className="block text-xs font-ui font-bold text-[var(--text-primary)] uppercase tracking-wider mb-2">
                  Challenge Domain
                </label>
                <select
                  value={domain}
                  onChange={(e) => setDomain(e.target.value)}
                  className="font-content"
                >
                  <option value="AI & LLMs">AI & Autonomous Agents</option>
                  <option value="Healthcare">Healthcare & BioTech</option>
                  <option value="Fintech">Fintech & DeFi</option>
                  <option value="Sustainability">Sustainability & CleanTech</option>
                  <option value="Cybersecurity">Cybersecurity & Zero-Knowledge</option>
                </select>
              </div>
            )}

            {/* CONSTRAINTS GRID */}
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <div>
                <label className="block text-xs font-ui font-bold text-[var(--text-primary)] uppercase tracking-wider mb-2">
                  Time Available
                </label>
                <select
                  value={constraints.time_available}
                  onChange={(e) => setConstraints({ ...constraints, time_available: e.target.value })}
                  className="font-content"
                >
                  <option value="24 hours">24 Hours</option>
                  <option value="36 hours">36 Hours</option>
                  <option value="48 hours">48 Hours</option>
                  <option value="1 week">1 Week Online</option>
                </select>
              </div>

              <div>
                <label className="block text-xs font-ui font-bold text-[var(--text-primary)] uppercase tracking-wider mb-2">
                  Team Size
                </label>
                <input
                  type="text"
                  value={constraints.team_size}
                  onChange={(e) => setConstraints({ ...constraints, team_size: e.target.value })}
                  className="font-content"
                />
              </div>

              <div>
                <label className="block text-xs font-ui font-bold text-[var(--text-primary)] uppercase tracking-wider mb-2">
                  Skills & APIs
                </label>
                <input
                  type="text"
                  value={constraints.skills}
                  onChange={(e) => setConstraints({ ...constraints, skills: e.target.value })}
                  className="font-content"
                />
              </div>
            </div>

            <div className="pt-2 flex justify-center">
              <button type="submit" className="btn-primary w-full sm:w-auto font-brand">
                <span>FIND MY HACKATHON ANGLE</span>
                <ArrowRight className="w-4 h-4" />
              </button>
            </div>
          </form>
        </div>
      )}

      {/* PROCESSING STATE */}
      {loading && (
        <div className="glass-panel p-10 text-center max-w-md mx-auto space-y-4 animate-fade-in shadow-sm">
          <div className="relative w-14 h-14 mx-auto flex items-center justify-center">
            <div className="absolute inset-0 rounded-full border-4 border-sky-200 border-t-[var(--btn-bg)] animate-spin" />
            <Terminal className="w-6 h-6 text-[var(--btn-bg)]" />
          </div>
          <h3 className="text-base font-extrabold text-[var(--text-primary)]">Extracting Core Ask & Predictable Approaches</h3>
          <p className="text-xs text-[var(--text-secondary)] font-mono">Benchmarking open-source solutions & scoping buildable MVP angles...</p>
        </div>
      )}

      {/* RESULTS STATE */}
      {results && !loading && (
        <div className="space-y-6 animate-fade-in">
          <div className="flex justify-between items-center">
            <h2 className="text-xl font-ui font-extrabold text-[var(--text-primary)]">Hackathon Opportunity Cards</h2>
            <button onClick={() => setResults(null)} className="btn-secondary text-xs font-ui">
              ← Refine Challenge
            </button>
          </div>

          {results.extraction && (
            <div className="glass-panel p-6 border-l-4 border-l-[var(--btn-bg)] space-y-4 shadow-xs">
              <h3 className="text-xs font-ui font-extrabold text-[var(--text-primary)] uppercase tracking-wider">Extracted Core Ask & Predictable Approaches</h3>
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="bg-[var(--input-bg)] p-4 rounded-xl border border-[var(--card-border)]">
                  <span className="text-xs font-ui font-bold text-[var(--text-primary)] block mb-1">Extracted Core Challenge Ask</span>
                  <p className="text-xs font-content text-[var(--text-secondary)]">{results.extraction.core_ask}</p>
                </div>

                <div className="bg-amber-100/70 p-4 rounded-xl border border-amber-300">
                  <span className="text-xs font-ui font-bold text-amber-900 block mb-1">Predictable Approaches (Built by 80% of teams)</span>
                  <ul className="list-disc list-inside text-xs font-content text-amber-900 space-y-1 font-medium">
                    {results.extraction.generic_approaches?.map((app, idx) => (
                      <li key={idx}>{app}</li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>
          )}

          <div className="grid grid-cols-1 gap-5">
            {results.opportunity_cards.map((card) => (
              <div key={card.id} className="glass-panel p-6 space-y-4 shadow-xs">
                <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-2">
                  <div>
                    <div className="flex flex-wrap gap-2 items-center mb-1">
                      <span className="px-2.5 py-0.5 rounded-full text-[10px] font-brand font-black uppercase tracking-wider badge-low">
                        Verdict: Low Saturation Angle
                      </span>
                      <span className={`px-2 py-0.5 rounded-full text-[9px] font-mono font-bold ${
                        card.evidence_mode === 'LIVE RESEARCH'
                          ? 'bg-emerald-100 text-emerald-800 border border-emerald-300'
                          : card.evidence_mode === 'MIXED'
                          ? 'bg-amber-100 text-amber-800 border border-amber-300'
                          : 'bg-rose-100 text-rose-800 border border-rose-300'
                      }`}>
                        {card.evidence_mode === 'LIVE RESEARCH' && '🟢 '}
                        {card.evidence_mode === 'MIXED' && '🟡 '}
                        {card.evidence_mode === 'SIMULATED / OFFLINE' && '🔴 '}
                        {card.evidence_mode}
                      </span>
                    </div>
                    <h3 className="text-lg font-ui font-bold text-[var(--text-primary)] mt-1">{card.title}</h3>
                  </div>

                  <div className="px-3 py-1 rounded-xl bg-[var(--input-bg)] border border-[var(--card-border)] text-[11px] text-[var(--text-primary)] font-mono font-bold flex items-center gap-1.5">
                    <Clock className="w-3.5 h-3.5" />
                    <span>{card.mvp_scope}</span>
                  </div>
                </div>

                <p className="text-xs font-content text-[var(--text-secondary)] leading-relaxed font-medium">{card.one_line_description}</p>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-4 pt-3 border-t border-[var(--card-border)] text-xs">
                  <div className="bg-[var(--input-bg)] p-4 rounded-xl border border-[var(--card-border)]">
                    <span className="font-ui font-bold text-[var(--text-muted)] block text-[10px] uppercase">Identified Landscape Gap</span>
                    <p className="text-[var(--text-primary)] font-content text-[11px] mt-1 font-medium">{card.gap_analysis?.identified_gap}</p>
                  </div>

                  <div className="bg-[var(--card-bg)] p-4 rounded-xl border border-[var(--btn-bg)]">
                    <span className="font-ui font-bold text-[var(--text-primary)] block text-[10px] uppercase">Technical Mechanism USP</span>
                    <p className="text-[var(--text-secondary)] font-content text-[11px] mt-1 font-medium">{card.gap_analysis?.usp}</p>
                  </div>

                  <div className="bg-[var(--input-bg)] p-4 rounded-xl border border-[var(--card-border)]">
                    <span className="font-ui font-bold text-[var(--text-muted)] block text-[10px] uppercase">Time-Scoped MVP Scope</span>
                    <p className="text-[var(--text-primary)] font-content text-[11px] mt-1 font-medium">{card.mvp_scope}</p>
                  </div>
                </div>

                {card.adversarial_evaluation && (
                  <div className="p-3 rounded-xl bg-amber-100/70 border border-amber-300 space-y-1 text-xs">
                    <div className="flex justify-between items-center text-[10px] font-mono font-bold text-amber-900 uppercase">
                      <span>Auto Adversarial Challenge: {card.adversarial_evaluation.verdict}</span>
                      <span className="text-amber-800">Feasibility: {card.adversarial_evaluation.feasibility_score}%</span>
                    </div>
                    <p className="text-amber-950 font-content text-[11px] italic">"{card.adversarial_evaluation.reasoning}"</p>
                  </div>
                )}

                <div className="flex justify-end pt-1">
                  <button
                    onClick={() => onSelectWorkspace({
                      id: card.id,
                      title: card.title,
                      one_line_description: card.one_line_description,
                      problem: card.problem,
                      proposed_mechanism: card.proposed_solution,
                      gap_analysis: card.gap_analysis,
                      evidence: card.existing_landscape,
                      judgment: { saturation_verdict: 'low' }
                    })}
                    className="btn-secondary text-xs font-ui"
                  >
                    Open Workspace & Run Adversarial Challenge
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

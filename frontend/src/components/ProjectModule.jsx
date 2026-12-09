import React, { useState } from 'react';
import { FolderKanban, Sparkles, ArrowRight, ArrowLeft, CheckCircle2, ShieldAlert, HelpCircle } from 'lucide-react';
import { processProject } from '../api';

export default function ProjectModule({ onNavigate, onSelectWorkspace }) {
  const [form, setForm] = useState({
    idea_domain_theme: '',
    skills: 'Python, FastAPI, React, AI',
    team_size: '2 members',
    timeline: '3 weeks',
    goals: 'portfolio',
    avoid: 'basic chatbots, facial attendance apps'
  });

  const [loading, setLoading] = useState(false);
  const [stageIndex, setStageIndex] = useState(0);
  const [results, setResults] = useState(null);
  const [showRejected, setShowRejected] = useState(false);

  const stages = [
    'Generating candidate ideas',
    'Searching existing solutions',
    'Checking GitHub',
    'Comparing similarity',
    'Filtering saturated ideas',
    'Building gap analysis',
    'Challenging surviving ideas'
  ];

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (loading) return;

    setLoading(true);

    setResults(null);
    setStageIndex(0);

    const interval = setInterval(() => {
      setStageIndex((prev) => (prev < stages.length - 1 ? prev + 1 : prev));
    }, 750);

    try {
      const data = await processProject(form);
      setResults(data);
    } catch (err) {
      const detail = err.response?.data?.detail || err.message;
      alert("Project Pipeline Error: " + (typeof detail === 'string' ? detail : JSON.stringify(detail)));
    } finally {
      clearInterval(interval);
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
          PROJECT
        </h1>
        <p className="text-xs sm:text-sm text-[var(--text-secondary)] font-content font-medium">
          Discover a differentiated project backed by evidence.
        </p>
      </div>

      {/* CENTERED FORM CARD */}
      {!loading && !results && (
        <div className="glass-panel p-8 space-y-5 max-w-2xl mx-auto shadow-xs">
          <form onSubmit={handleSubmit} className="space-y-5">
            <div>
              <label className="block text-xs font-ui font-bold text-[var(--text-primary)] uppercase tracking-wider mb-1">
                Do you already have an idea, domain, or theme in mind?
              </label>
              <p className="text-xs font-content text-[var(--text-secondary)] mb-2">
                Optional — tell NOVA what you'd like to build around, and we'll discover differentiated project opportunities within it.
              </p>
              <input
                type="text"
                value={form.idea_domain_theme}
                onChange={(e) => setForm({ ...form, idea_domain_theme: e.target.value })}
                placeholder="e.g. Food delivery, Healthcare, Climate tech, Cybersecurity..."
              />
            </div>

            <div>
              <label className="block text-xs font-ui font-bold text-[var(--text-primary)] uppercase tracking-wider mb-2">
                Skills & Interests
              </label>
              <input
                type="text"
                value={form.skills}
                onChange={(e) => setForm({ ...form, skills: e.target.value })}
                placeholder="e.g. Python, React, Computer Vision, Cybersecurity"
                required
              />
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <div>
                <label className="block text-xs font-ui font-bold text-[var(--text-primary)] uppercase tracking-wider mb-2">
                  Team Size
                </label>
                <select
                  value={form.team_size}
                  onChange={(e) => setForm({ ...form, team_size: e.target.value })}
                >
                  <option value="1 person (Solo)">1 person (Solo)</option>
                  <option value="2 members">2 members</option>
                  <option value="3-4 members">3-4 members</option>
                </select>
              </div>

              <div>
                <label className="block text-xs font-ui font-bold text-[var(--text-primary)] uppercase tracking-wider mb-2">
                  Timeline
                </label>
                <select
                  value={form.timeline}
                  onChange={(e) => setForm({ ...form, timeline: e.target.value })}
                >
                  <option value="2 weeks">2 weeks</option>
                  <option value="1 month">1 month</option>
                  <option value="Semester project">Semester project</option>
                </select>
              </div>

              <div>
                <label className="block text-xs font-ui font-bold text-[var(--text-primary)] uppercase tracking-wider mb-2">
                  Goal
                </label>
                <select
                  value={form.goals}
                  onChange={(e) => setForm({ ...form, goals: e.target.value })}
                >
                  <option value="portfolio">Portfolio</option>
                  <option value="hackathon">Hackathon</option>
                  <option value="research">Research</option>
                  <option value="placement">Placement</option>
                  <option value="startup">Startup</option>
                </select>
              </div>
            </div>

            <div>
              <label className="block text-xs font-ui font-bold text-[var(--text-primary)] uppercase tracking-wider mb-2">
                Things to Avoid (Optional)
              </label>
              <input
                type="text"
                value={form.avoid}
                onChange={(e) => setForm({ ...form, avoid: e.target.value })}
                placeholder="e.g. basic chatbots, facial attendance apps, simple todo lists"
              />
            </div>

            <div className="pt-2 flex justify-center">
              <button type="submit" className="btn-primary w-full sm:w-auto font-brand">
                <span>DISCOVER MY PROJECT</span>
                <ArrowRight className="w-4 h-4" />
              </button>
            </div>
          </form>
        </div>
      )}

      {/* RESEARCH PIPELINE PROGRESS LOADER */}
      {loading && (
        <div className="glass-panel p-10 text-center max-w-md mx-auto space-y-6 animate-fade-in shadow-sm">
          <div className="relative w-14 h-14 mx-auto flex items-center justify-center">
            <div className="absolute inset-0 rounded-full border-4 border-purple-200 border-t-[var(--btn-bg)] animate-spin" />
            <Sparkles className="w-6 h-6 text-[var(--btn-bg)]" />
          </div>

          <div className="space-y-1">
            <h3 className="text-base font-extrabold text-[var(--text-primary)]">Researching Differentiation Pipeline</h3>
            <p className="text-xs font-mono text-[var(--text-primary)] font-bold">{stages[stageIndex]}</p>
          </div>

          <div className="space-y-2 text-left pt-3 border-t border-[var(--card-border)] text-xs">
            {stages.map((stg, i) => (
              <div key={i} className="flex items-center space-x-2.5">
                {i < stageIndex ? (
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600 flex-shrink-0" />
                ) : i === stageIndex ? (
                  <div className="w-3.5 h-3.5 rounded-full border-2 border-[var(--btn-bg)] border-t-transparent animate-spin flex-shrink-0" />
                ) : (
                  <div className="w-3.5 h-3.5 rounded-full border border-[var(--text-muted)] flex-shrink-0" />
                )}
                <span className={i <= stageIndex ? 'text-[var(--text-primary)] font-semibold' : 'text-[var(--text-muted)]'}>
                  {stg}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* SURVIVOR RESEARCH CARDS */}
      {results && !loading && (
        <div className="space-y-6 animate-fade-in">
          <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3">
            <div>
              <h2 className="text-xl font-ui font-extrabold text-[var(--text-primary)]">Surviving Concept Cards ({results.survivors.length})</h2>
              <p className="text-xs text-[var(--text-secondary)] font-content font-medium mt-0.5">
                Verified against GitHub & Web evidence retrieval.
              </p>
            </div>

            <div className="flex items-center space-x-3">
              <button onClick={() => setResults(null)} className="btn-secondary text-xs font-ui">
                ← Refine Search
              </button>

              <button
                onClick={() => setShowRejected(!showRejected)}
                className="text-xs font-ui font-semibold text-[var(--text-secondary)] hover:text-[var(--text-primary)] underline flex items-center gap-1"
              >
                <HelpCircle className="w-3.5 h-3.5" />
                <span>{showRejected ? 'Hide Rejected' : `Why were ${results.total_rejected} ideas rejected?`}</span>
              </button>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
            {results.survivors.map((survivor) => (
              <div
                key={survivor.id}
                className="glass-panel p-6 glass-card-hover flex flex-col justify-between space-y-4 group cursor-pointer transition-all shadow-xs hover:shadow-md"
                onClick={() => onSelectWorkspace(survivor)}
              >
                <div>
                  <div className="flex justify-between items-start mb-2">
                    <div className="flex flex-wrap gap-1.5 items-center">
                      <span className="px-2.5 py-0.5 rounded-full text-[10px] font-ui font-black uppercase tracking-wider badge-low">
                        Saturation: {survivor.saturation_verdict.toUpperCase()}
                      </span>
                      <span className={`px-2 py-0.5 rounded-full text-[9px] font-mono font-bold ${
                        survivor.evidence_mode === 'LIVE RESEARCH'
                          ? 'bg-emerald-100 text-emerald-800 border border-emerald-300'
                          : survivor.evidence_mode === 'MIXED'
                          ? 'bg-amber-100 text-amber-800 border border-amber-300'
                          : 'bg-rose-100 text-rose-800 border border-rose-300'
                      }`}>
                        {survivor.evidence_mode === 'LIVE RESEARCH' && '🟢 '}
                        {survivor.evidence_mode === 'MIXED' && '🟡 '}
                        {survivor.evidence_mode === 'SIMULATED / OFFLINE' && '🔴 '}
                        {survivor.evidence_mode}
                      </span>
                    </div>

                    <div className="text-right">
                      <span className="text-[10px] text-[var(--text-muted)] block font-ui font-semibold">Survival Score</span>
                      <span className="text-sm font-black font-brand text-[var(--btn-bg)]">{survivor.survival_score} / 100</span>
                    </div>
                  </div>

                  <h3 className="text-base font-ui font-bold text-[var(--text-primary)] group-hover:text-[var(--btn-bg)] transition-colors">
                    {survivor.title}
                  </h3>
                  <p className="text-xs font-content text-[var(--text-secondary)] mt-1 line-clamp-2 leading-relaxed">
                    {survivor.one_line_description}
                  </p>
                </div>

                <div className="space-y-2 pt-3 border-t border-[var(--card-border)] text-xs">
                  <div>
                    <span className="text-[10px] font-ui font-bold text-[var(--text-primary)] uppercase tracking-wider block">Identified Gap</span>
                    <p className="text-[var(--text-secondary)] font-content text-[11px] line-clamp-1 mt-0.5 font-medium">{survivor.gap_analysis?.identified_gap}</p>
                  </div>

                  <div>
                    <span className="text-[10px] font-ui font-bold text-[var(--text-primary)] uppercase tracking-wider block">Technical Mechanism USP</span>
                    <p className="text-[var(--text-secondary)] font-content text-[11px] line-clamp-1 mt-0.5 font-medium">{survivor.gap_analysis?.usp}</p>
                  </div>

                  {survivor.adversarial_evaluation && (
                    <div className="p-2.5 rounded-xl bg-amber-50/80 border border-amber-200/80 space-y-1">
                      <div className="flex justify-between items-center text-[10px] font-mono font-bold">
                        <span className="text-amber-800 uppercase">Auto Adversarial Pass: {survivor.adversarial_evaluation.verdict}</span>
                        <span className="text-amber-700">Feasibility: {survivor.feasibility_score}%</span>
                      </div>
                      <p className="text-[10.5px] font-content text-amber-900 italic line-clamp-2 leading-relaxed">
                        "{survivor.adversarial_evaluation.reasoning}"
                      </p>
                    </div>
                  )}
                </div>

                <button className="w-full py-2 rounded-xl bg-[var(--input-bg)] border border-[var(--card-border)] group-hover:bg-[var(--card-bg)] text-[var(--text-primary)] text-xs font-ui font-bold flex items-center justify-center space-x-1 transition-colors">
                  <span>Inspect Idea</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </button>
              </div>
            ))}
          </div>

          {/* REJECTED CANDIDATES DRAWER */}
          {showRejected && (
            <div className="p-6 rounded-2xl bg-rose-100/60 border border-rose-200 space-y-4 animate-fade-in">
              <div className="flex items-center space-x-2 text-rose-800">
                <ShieldAlert className="w-4 h-4" />
                <h3 className="font-bold text-sm">Filtered Out Saturated Candidates ({results.rejected.length})</h3>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                {results.rejected.map((rej, idx) => (
                  <div key={idx} className="p-4 rounded-xl bg-[var(--card-bg)] border border-rose-200 text-xs space-y-2 shadow-xs">
                    <div className="flex justify-between items-center">
                      <span className="font-bold text-[var(--text-primary)]">{rej.title}</span>
                      <span className="px-2 py-0.5 rounded text-[9px] font-bold bg-rose-100 text-rose-800 border border-rose-300">
                        {rej.judgment?.saturation_verdict.toUpperCase()} SATURATION
                      </span>
                    </div>
                    <p className="text-[var(--text-secondary)] text-[11px]">{rej.one_line_description}</p>
                    <p className="text-rose-900 text-[11px] font-mono bg-rose-50/80 p-2.5 rounded-lg border border-rose-200">
                      {rej.rejection_reason}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

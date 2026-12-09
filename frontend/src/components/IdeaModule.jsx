import React, { useState } from 'react';
import { Lightbulb, Sparkles, ArrowLeft, ArrowRight, CheckCircle2, ShieldAlert, ExternalLink, Star, Layers, XCircle, PlusCircle, MinusCircle, FastForward, Check } from 'lucide-react';
import { analyzeIdea } from '../api';

export default function IdeaModule({ onNavigate, onSelectWorkspace }) {
  const [form, setForm] = useState(() => {
    const draft = sessionStorage.getItem('nova_draft_idea');
    return {
      idea_text: draft || "an app that minimizes delivery charge, can deliver groceries, food, things, basically one app for everything but cheaper delivery",
      target_users: "",
      skills: "",
      team_size: "",
      timeline: "",
      goals: ""
    };
  });

  const [showOptional, setShowOptional] = useState(false);
  const [loading, setLoading] = useState(false);
  const [stageIndex, setStageIndex] = useState(0);
  const [results, setResults] = useState(null);

  const researchStages = [
    "Understanding & structuring your rough idea...",
    "Extracting underlying problem & target users...",
    "Finding existing commercial products & market solutions...",
    "Searching GitHub open-source implementations...",
    "Comparing problem & solution overlap...",
    "Identifying saturated areas & landscape gaps...",
    "Formulating ADD / REMOVE / SKIP / KEEP critique matrix...",
    "Generating mechanism-based USPs & star score..."
  ];

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!form.idea_text.trim() || loading) return;

    setLoading(true);

    setResults(null);
    setStageIndex(0);

    const interval = setInterval(() => {
      setStageIndex((prev) => (prev < researchStages.length - 1 ? prev + 1 : prev));
    }, 700);

    try {
      const data = await analyzeIdea(form);
      setResults(data);
    } catch (err) {
      let errorMessage = err.message;
      if (err.response?.data?.detail) {
        errorMessage = typeof err.response.data.detail === 'string'
          ? err.response.data.detail
          : JSON.stringify(err.response.data.detail);
      } else if (err.code === 'ECONNABORTED' || err.message?.includes('timeout')) {
        errorMessage = "Analysis request timed out while contacting the research service. Please check your connection and try again.";
      } else if (err.message === 'Network Error' || err.code === 'ERR_NETWORK') {
        errorMessage = "Backend unavailable or CORS policy error. Please verify that the backend server is running at http://127.0.0.1:8000.";
      }
      alert("Idea Analysis pipeline error: " + errorMessage);
    } finally {
      clearInterval(interval);
      setLoading(false);
    }
  };

  const getVerdictBadgeClass = (verdict) => {
    switch (verdict?.toUpperCase()) {
      case 'BUILD':
        return 'bg-emerald-100 text-emerald-800 border-emerald-300';
      case 'MODIFY':
        return 'bg-amber-100 text-amber-900 border-amber-300';
      case 'RECONSIDER':
        return 'bg-orange-100 text-orange-900 border-orange-300';
      case 'DON\'T BUILD':
        return 'bg-rose-100 text-rose-900 border-rose-300';
      default:
        return 'bg-amber-100 text-amber-900 border-amber-300';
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

        <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-[#FFF2CC] border border-[#E8D49E] text-[var(--text-primary)] text-xs font-ui font-bold mb-1 shadow-xs">
          <Lightbulb className="w-4 h-4 text-[#8C6D23]" />
          <span>NOVA CORE INTELLIGENCE</span>
        </div>

        <h1 className="text-3xl font-brand font-extrabold text-[var(--text-primary)] tracking-tight">
          IDEA STRESS TEST & ANALYZER
        </h1>
        <p className="text-xs sm:text-sm text-[var(--text-secondary)] font-content font-medium">
          Bring your rough idea. We'll research existing landscape, challenge it, and build exact differentiation.
        </p>
      </div>

      {/* CENTERED INPUT FORM */}
      {!loading && !results && (
        <div className="glass-panel p-8 space-y-6 max-w-2xl mx-auto shadow-xs border border-[var(--card-border)] bg-[var(--card-bg)]">
          <form onSubmit={handleSubmit} className="space-y-5">
            <div>
              <label className="block text-sm font-ui font-bold text-[var(--text-primary)] mb-1">
                What are you thinking of building?
              </label>
              <p className="text-xs text-[var(--text-secondary)] font-content mb-3 leading-relaxed">
                Describe your idea in your own words. It doesn't need to be polished, technical, or well-worded.
              </p>
              <textarea
                rows={4}
                value={form.idea_text}
                onChange={(e) => setForm({ ...form, idea_text: e.target.value })}
                placeholder="Example: an app that reduces delivery charges by combining grocery, food and other deliveries..."
                required
                className="w-full text-sm font-content font-medium leading-relaxed"
              />
            </div>

            {/* OPTIONAL CONTEXT TOGGLE */}
            <div className="pt-1">
              <button
                type="button"
                onClick={() => setShowOptional(!showOptional)}
                className="text-xs font-ui font-bold text-[var(--btn-bg)] hover:underline flex items-center space-x-1"
              >
                <span>{showOptional ? '– Hide Optional Context' : '+ Add Optional Context (Target Users, Skills, Timeline)'}</span>
              </button>

              {showOptional && (
                <div className="mt-4 p-4 rounded-xl bg-[var(--input-bg)] border border-[var(--input-border)] space-y-4 animate-fade-in">
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    <div>
                      <label className="block text-[11px] font-ui font-bold uppercase tracking-wider text-[var(--text-primary)] mb-1">
                        Target Users (Optional)
                      </label>
                      <input
                        type="text"
                        value={form.target_users}
                        onChange={(e) => setForm({ ...form, target_users: e.target.value })}
                        placeholder="e.g. College students, urban shoppers"
                      />
                    </div>
                    <div>
                      <label className="block text-[11px] font-ui font-bold uppercase tracking-wider text-[var(--text-primary)] mb-1">
                        Skills / Tech (Optional)
                      </label>
                      <input
                        type="text"
                        value={form.skills}
                        onChange={(e) => setForm({ ...form, skills: e.target.value })}
                        placeholder="e.g. Python, React, Mobile app"
                      />
                    </div>
                  </div>

                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                    <div>
                      <label className="block text-[11px] font-ui font-bold uppercase tracking-wider text-[var(--text-primary)] mb-1">
                        Team Size
                      </label>
                      <input
                        type="text"
                        value={form.team_size}
                        onChange={(e) => setForm({ ...form, team_size: e.target.value })}
                        placeholder="e.g. 2 members"
                      />
                    </div>
                    <div>
                      <label className="block text-[11px] font-ui font-bold uppercase tracking-wider text-[var(--text-primary)] mb-1">
                        Timeline
                      </label>
                      <input
                        type="text"
                        value={form.timeline}
                        onChange={(e) => setForm({ ...form, timeline: e.target.value })}
                        placeholder="e.g. 3 weeks"
                      />
                    </div>
                    <div>
                      <label className="block text-[11px] font-ui font-bold uppercase tracking-wider text-[var(--text-primary)] mb-1">
                        Project Goal
                      </label>
                      <input
                        type="text"
                        value={form.goals}
                        onChange={(e) => setForm({ ...form, goals: e.target.value })}
                        placeholder="e.g. Portfolio / Startup"
                      />
                    </div>
                  </div>
                </div>
              )}
            </div>

            <div className="pt-2 flex justify-center">
              <button type="submit" className="btn-primary w-full sm:w-auto text-base py-3 px-8 shadow-md">
                <Sparkles className="w-4 h-4" />
                <span>ANALYZE MY IDEA</span>
                <ArrowRight className="w-4 h-4" />
              </button>
            </div>
          </form>
        </div>
      )}

      {/* LIVE RESEARCH PROGRESS LOADER */}
      {loading && (
        <div className="glass-panel p-10 text-center max-w-md mx-auto space-y-6 animate-fade-in shadow-xs border border-[var(--card-border)] bg-[var(--card-bg)]">
          <div className="relative w-14 h-14 mx-auto flex items-center justify-center">
            <div className="absolute inset-0 rounded-full border-4 border-[#E8D49E] border-t-[var(--btn-bg)] animate-spin" />
            <Lightbulb className="w-6 h-6 text-[var(--btn-bg)]" />
          </div>

          <div className="space-y-1">
            <h3 className="text-base font-ui font-extrabold text-[var(--text-primary)]">Executing Idea Stress Test Pipeline</h3>
            <p className="text-xs font-mono text-[var(--btn-bg)] font-bold">{researchStages[stageIndex]}</p>
          </div>

          <div className="space-y-2 text-left pt-3 border-t border-[var(--card-border)] text-xs">
            {researchStages.map((stg, i) => (
              <div key={i} className="flex items-center space-x-2.5">
                {i < stageIndex ? (
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-700 flex-shrink-0" />
                ) : i === stageIndex ? (
                  <div className="w-3.5 h-3.5 rounded-full border-2 border-[var(--btn-bg)] border-t-transparent animate-spin flex-shrink-0" />
                ) : (
                  <div className="w-3.5 h-3.5 rounded-full border border-[var(--text-muted)] flex-shrink-0" />
                )}
                <span className={i <= stageIndex ? 'text-[var(--text-primary)] font-content font-semibold' : 'text-[var(--text-muted)] font-content'}>
                  {stg}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* DETAILED RESULTS DISPLAY */}
      {results && !loading && (
        <div className="space-y-8 animate-fade-in">
          {/* VERDICT & RATING BANNER */}
          <div className="glass-panel p-6 sm:p-8 space-y-6 shadow-xs border border-[var(--card-border)] bg-[var(--card-bg)]">
            <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 border-b border-[var(--card-border)] pb-5">
              <div>
                <span className="text-xs font-ui font-bold uppercase tracking-wider text-[var(--text-muted)] block mb-1">
                  NOVA Evaluation Verdict
                </span>
                <div className="flex items-center space-x-3">
                  <span className={`px-4 py-1.5 rounded-full text-base font-brand font-black uppercase tracking-wider border shadow-xs ${getVerdictBadgeClass(results.verdict)}`}>
                    VERDICT: {results.verdict}
                  </span>
                  <span className="text-xs font-mono text-[var(--text-secondary)] font-bold">
                    Mode: {results.evidence_mode}
                  </span>
                </div>
              </div>

              <div className="flex items-center space-x-3 bg-[var(--input-bg)] px-5 py-3 rounded-2xl border border-[var(--card-border)]">
                <Star className="w-6 h-6 text-[var(--btn-bg)] fill-[var(--btn-bg)]" />
                <div>
                  <span className="text-[10px] font-ui text-[var(--text-muted)] block font-bold uppercase">Overall Idea Score</span>
                  <span className="text-xl font-brand font-black text-[var(--text-primary)]">
                    {results.star_rating}
                  </span>
                </div>
              </div>
            </div>

            {/* VERDICT REASONING */}
            <div className="p-4 rounded-xl bg-[var(--input-bg)] border border-[var(--card-border)] space-y-1">
              <span className="text-xs font-extrabold text-[var(--text-primary)] uppercase tracking-wider block">
                Frank Evaluation Assessment
              </span>
              <p className="text-xs text-[var(--text-secondary)] leading-relaxed font-medium">
                {results.verdict_reasoning}
              </p>
            </div>

            {/* MULTI-DIMENSIONAL SCORING MATRIX */}
            {results.scoring && (
              <div className="space-y-3 pt-2">
                <h4 className="text-xs font-extrabold uppercase tracking-wider text-[var(--text-primary)]">
                  Dimensional Score Matrix
                </h4>
                <div className="grid grid-cols-2 sm:grid-cols-5 gap-3 text-center text-xs">
                  <div className="p-3 rounded-xl bg-[var(--input-bg)] border border-[var(--card-border)]">
                    <span className="text-[10px] font-bold text-[var(--text-muted)] block uppercase">Problem Strength</span>
                    <span className="text-base font-black text-[var(--text-primary)] font-mono">{results.scoring.problem_strength || 7} / 10</span>
                  </div>
                  <div className="p-3 rounded-xl bg-[var(--input-bg)] border border-[var(--card-border)]">
                    <span className="text-[10px] font-bold text-[var(--text-muted)] block uppercase">Differentiation</span>
                    <span className="text-base font-black text-[var(--text-primary)] font-mono">{results.scoring.differentiation || 5} / 10</span>
                  </div>
                  <div className="p-3 rounded-xl bg-[var(--input-bg)] border border-[var(--card-border)]">
                    <span className="text-[10px] font-bold text-[var(--text-muted)] block uppercase">Saturation Penalty</span>
                    <span className="text-base font-black text-rose-800 font-mono">{results.scoring.existing_saturation_penalty || 3} / 10</span>
                  </div>
                  <div className="p-3 rounded-xl bg-[var(--input-bg)] border border-[var(--card-border)]">
                    <span className="text-[10px] font-bold text-[var(--text-muted)] block uppercase">Feasibility</span>
                    <span className="text-base font-black text-[var(--text-primary)] font-mono">{results.scoring.feasibility || 7} / 10</span>
                  </div>
                  <div className="p-3 rounded-xl bg-[var(--input-bg)] border border-[var(--card-border)] col-span-2 sm:col-span-1">
                    <span className="text-[10px] font-bold text-[var(--text-muted)] block uppercase">USP Potential</span>
                    <span className="text-base font-black text-[var(--btn-bg)] font-mono">{results.scoring.usp_potential || 7} / 10</span>
                  </div>
                </div>
              </div>
            )}
          </div>

          {/* STRUCTURED IDEA UNDERSTANDING */}
          {results.structured_idea && (
            <div className="glass-panel p-6 space-y-4 border border-[var(--card-border)] bg-[var(--card-bg)] shadow-xs">
              <h3 className="text-sm font-extrabold text-[var(--text-primary)] uppercase tracking-wider flex items-center space-x-2">
                <Layers className="w-4 h-4 text-[var(--btn-bg)]" />
                <span>Structured Idea Interpretation</span>
              </h3>

              <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
                <div className="p-4 rounded-xl bg-[var(--input-bg)] border border-[var(--card-border)] space-y-1">
                  <span className="text-[10px] font-bold text-[var(--text-muted)] uppercase block">Interpreted Concept</span>
                  <p className="text-[var(--text-primary)] font-bold text-[12px]">{results.structured_idea.interpreted_concept}</p>
                </div>
                <div className="p-4 rounded-xl bg-[var(--input-bg)] border border-[var(--card-border)] space-y-1">
                  <span className="text-[10px] font-bold text-[var(--text-muted)] uppercase block">Core Problem</span>
                  <p className="text-[var(--text-secondary)] font-medium">{results.structured_idea.core_problem}</p>
                </div>
                <div className="p-4 rounded-xl bg-[var(--input-bg)] border border-[var(--card-border)] space-y-1">
                  <span className="text-[10px] font-bold text-[var(--text-muted)] uppercase block">Target Users</span>
                  <p className="text-[var(--text-secondary)] font-medium">{results.structured_idea.target_users}</p>
                </div>
              </div>
            </div>
          )}

          {/* CRITIQUE & ACTION MATRIX: ADD / REMOVE / SKIP / KEEP */}
          {results.action_matrix && (
            <div className="space-y-4">
              <h3 className="text-base font-extrabold text-[var(--text-primary)] uppercase tracking-wider">
                Actionable Critique & Refinement Matrix
              </h3>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
                {/* WHAT TO ADD */}
                <div className="glass-panel p-6 border-l-4 border-l-emerald-600 space-y-3 bg-[var(--card-bg)] shadow-xs">
                  <div className="flex items-center space-x-2 text-emerald-800">
                    <PlusCircle className="w-5 h-5 flex-shrink-0" />
                    <h4 className="font-extrabold text-sm uppercase tracking-wider">What to Add (Differentiation Drivers)</h4>
                  </div>
                  <ul className="space-y-2 text-xs text-[var(--text-primary)] font-medium">
                    {results.action_matrix.what_to_add?.map((item, idx) => (
                      <li key={idx} className="p-2.5 rounded-lg bg-[var(--input-bg)] border border-[var(--card-border)] leading-relaxed">
                        {item}
                      </li>
                    ))}
                  </ul>
                </div>

                {/* WHAT TO REMOVE */}
                <div className="glass-panel p-6 border-l-4 border-l-rose-600 space-y-3 bg-[var(--card-bg)] shadow-xs">
                  <div className="flex items-center space-x-2 text-rose-800">
                    <MinusCircle className="w-5 h-5 flex-shrink-0" />
                    <h4 className="font-extrabold text-sm uppercase tracking-wider">What to Remove (Generic / Saturated Parts)</h4>
                  </div>
                  <ul className="space-y-2 text-xs text-[var(--text-primary)] font-medium">
                    {results.action_matrix.what_to_remove?.map((item, idx) => (
                      <li key={idx} className="p-2.5 rounded-lg bg-rose-50 border border-rose-200 text-rose-950 leading-relaxed">
                        {item}
                      </li>
                    ))}
                  </ul>
                </div>

                {/* WHAT TO SKIP */}
                <div className="glass-panel p-6 border-l-4 border-l-amber-600 space-y-3 bg-[var(--card-bg)] shadow-xs">
                  <div className="flex items-center space-x-2 text-amber-800">
                    <FastForward className="w-5 h-5 flex-shrink-0" />
                    <h4 className="font-extrabold text-sm uppercase tracking-wider">What to Skip (Postpone for MVP V1)</h4>
                  </div>
                  <ul className="space-y-2 text-xs text-[var(--text-primary)] font-medium">
                    {results.action_matrix.what_to_skip?.map((item, idx) => (
                      <li key={idx} className="p-2.5 rounded-lg bg-amber-50 border border-amber-200 text-amber-950 leading-relaxed">
                        {item}
                      </li>
                    ))}
                  </ul>
                </div>

                {/* WHAT TO KEEP */}
                <div className="glass-panel p-6 border-l-4 border-l-sky-600 space-y-3 bg-[var(--card-bg)] shadow-xs">
                  <div className="flex items-center space-x-2 text-sky-800">
                    <Check className="w-5 h-5 flex-shrink-0" />
                    <h4 className="font-extrabold text-sm uppercase tracking-wider">What to Keep (Core Strengths)</h4>
                  </div>
                  <ul className="space-y-2 text-xs text-[var(--text-primary)] font-medium">
                    {results.action_matrix.what_to_keep?.map((item, idx) => (
                      <li key={idx} className="p-2.5 rounded-lg bg-sky-50 border border-sky-200 text-sky-950 leading-relaxed">
                        {item}
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>
          )}

          {/* RECOMMENDED MECHANISM USP */}
          {results.recommended_usp && (
            <div className="glass-panel p-6 sm:p-8 space-y-5 border-2 border-[var(--btn-bg)] bg-[var(--card-bg)] shadow-md">
              <div className="flex justify-between items-start flex-wrap gap-2">
                <div>
                  <span className="text-[10px] font-extrabold uppercase tracking-widest text-[var(--btn-bg)] block mb-1">
                    NOVA's Recommended Technical USP
                  </span>
                  <h3 className="text-xl font-extrabold text-[var(--text-primary)]">
                    {results.recommended_usp.name}
                  </h3>
                </div>

                <div className="flex gap-2">
                  <span className="px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-[var(--input-bg)] text-[var(--text-primary)] border border-[var(--card-border)]">
                    Evidence: {results.recommended_usp.evidence_strength}
                  </span>
                  <span className="px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-emerald-100 text-emerald-800 border border-emerald-300">
                    Diff: {results.recommended_usp.differentiation}
                  </span>
                </div>
              </div>

              <div className="p-4 rounded-xl bg-[var(--input-bg)] border border-[var(--card-border)] space-y-2">
                <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--text-muted)] block">Mechanism Description</span>
                <p className="text-xs text-[var(--text-primary)] font-semibold leading-relaxed">
                  {results.recommended_usp.mechanism_description}
                </p>
              </div>

              <div className="p-4 rounded-xl bg-[var(--input-bg)] border border-[var(--card-border)] space-y-2">
                <span className="text-[10px] font-bold uppercase tracking-wider text-[var(--text-muted)] block">Why This USP? (Evidence Rationale)</span>
                <p className="text-xs text-[var(--text-secondary)] font-medium leading-relaxed">
                  {results.recommended_usp.why_this_usp}
                </p>
              </div>

              {results.alternative_usps && results.alternative_usps.length > 0 && (
                <div className="pt-2 border-t border-[var(--card-border)] text-xs space-y-1">
                  <span className="font-bold text-[var(--text-muted)] uppercase block text-[10px]">Alternative Mechanism Angles</span>
                  <div className="flex flex-wrap gap-2 pt-1">
                    {results.alternative_usps.map((alt, idx) => (
                      <span key={idx} className="px-3 py-1 rounded-lg bg-[var(--input-bg)] border border-[var(--card-border)] text-[var(--text-primary)] font-medium">
                        • {alt}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {/* LIVE EVIDENCE STATUS BREAKDOWN */}
          {results.retrieval_status && (
            <div className="glass-panel p-5 border border-[var(--card-border)] bg-[var(--card-bg)] space-y-3 shadow-xs">
              <div className="flex justify-between items-center flex-wrap gap-2">
                <span className="text-xs font-extrabold uppercase tracking-wider text-[var(--text-primary)] flex items-center space-x-2">
                  <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                  <span>Live Research Status</span>
                </span>
                <span className="text-[11px] font-bold px-2.5 py-0.5 rounded-full bg-emerald-100 text-emerald-800 border border-emerald-300">
                  {results.evidence_mode || "LIVE RESEARCH"}
                </span>
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
                <div className="p-3 rounded-xl bg-[var(--input-bg)] border border-[var(--card-border)]">
                  <span className="text-[10px] font-bold text-[var(--text-muted)] block uppercase">Web Search</span>
                  <span className="font-extrabold text-[var(--text-primary)]">
                    {results.retrieval_status.web_sources_verified || 0} Verified
                  </span>
                  <span className="text-[10px] text-[var(--text-secondary)] block truncate mt-0.5 font-mono">
                    {results.retrieval_status.web_status || "OK"}
                  </span>
                </div>

                <div className="p-3 rounded-xl bg-[var(--input-bg)] border border-[var(--card-border)]">
                  <span className="text-[10px] font-bold text-[var(--text-muted)] block uppercase">GitHub Search</span>
                  <span className="font-extrabold text-[var(--text-primary)]">
                    {results.retrieval_status.github_sources_verified || 0} Verified
                  </span>
                  <span className="text-[10px] text-[var(--text-secondary)] block truncate mt-0.5 font-mono">
                    {results.retrieval_status.github_status || "OK"}
                  </span>
                </div>

                <div className="p-3 rounded-xl bg-[var(--input-bg)] border border-[var(--card-border)]">
                  <span className="text-[10px] font-bold text-[var(--text-muted)] block uppercase">Passed to Reasoning</span>
                  <span className="font-extrabold text-[var(--text-primary)]">
                    {results.retrieval_status.evidence_passed_to_llm || 0} Sources
                  </span>
                </div>

                <div className="p-3 rounded-xl bg-[var(--input-bg)] border border-[var(--card-border)]">
                  <span className="text-[10px] font-bold text-[var(--text-muted)] block uppercase">Cited in Claims</span>
                  <span className="font-extrabold text-[var(--btn-bg)] font-mono">
                    {results.retrieval_status.evidence_used_in_analysis || (results.evidence ? results.evidence.length : 0)} Cited
                  </span>
                </div>
              </div>
            </div>
          )}

          {/* RETRIEVED LANDSCAPE EVIDENCE PROOF */}
          {results.evidence && results.evidence.length > 0 && (
            <div className="space-y-4">
              <div className="flex justify-between items-center">
                <h3 className="text-sm font-extrabold text-[var(--text-primary)] uppercase tracking-wider">
                  Retrieved Live Evidence ({results.evidence.length} Verified Sources)
                </h3>
                <span className="text-xs font-mono text-[var(--text-muted)] font-bold">Web + GitHub Live Proof</span>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
                {results.evidence.map((item, idx) => (
                  <div
                    key={idx}
                    className="p-4 rounded-xl bg-[var(--card-bg)] border border-[var(--card-border)] hover:border-[var(--btn-bg)] flex flex-col justify-between space-y-2 group transition-all shadow-xs"
                  >
                    <div className="space-y-1.5">
                      <div className="flex items-center justify-between">
                        <div className="flex items-center space-x-2">
                          <span className="text-[10px] font-mono font-black uppercase px-2 py-0.5 rounded bg-[var(--btn-bg)] text-white">
                            {item.evidence_id || (item.source === 'github' ? `GH-00${idx+1}` : `WEB-00${idx+1}`)}
                          </span>
                          <span className="text-[9px] font-bold uppercase px-2 py-0.5 rounded bg-[var(--input-bg)] text-[var(--text-primary)] border border-[var(--card-border)]">
                            {item.source_type || item.source}
                          </span>
                        </div>
                        <a
                          href={item.url}
                          target="_blank"
                          rel="noreferrer"
                          className="text-[var(--btn-bg)] hover:underline inline-flex items-center space-x-1 font-bold text-[11px]"
                        >
                          <span>Visit Source</span>
                          <ExternalLink className="w-3.5 h-3.5" />
                        </a>
                      </div>

                      <h4 className="font-extrabold text-[var(--text-primary)] text-[13px] leading-snug">
                        {item.title}
                      </h4>

                      <p className="text-[11px] text-[var(--text-secondary)] font-medium leading-relaxed">
                        {item.snippet || item.description}
                      </p>

                      {item.what_it_proves && (
                        <div className="p-2.5 rounded-lg bg-[var(--input-bg)] border border-[var(--card-border)] text-[11px] space-y-0.5">
                          <span className="text-[9px] font-bold uppercase text-[var(--text-muted)] block">What This Proves:</span>
                          <p className="text-[var(--text-primary)] font-semibold">{item.what_it_proves}</p>
                        </div>
                      )}

                      {item.why_nova_used_it && (
                        <div className="p-2.5 rounded-lg bg-sky-50 border border-sky-200 text-[11px] text-sky-950 space-y-0.5">
                          <span className="text-[9px] font-bold uppercase text-sky-800 block">Why NOVA Used It:</span>
                          <p className="font-medium">{item.why_nova_used_it}</p>
                        </div>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* ACTION FOOTER */}
          <div className="pt-4 flex flex-col sm:flex-row justify-center items-center gap-4">
            <button
              onClick={() => setResults(null)}
              className="btn-secondary text-xs px-6 py-2.5"
            >
              ← Analyze Another Idea
            </button>

            {onSelectWorkspace && (
              <button
                onClick={() => onSelectWorkspace({
                  id: `idea-${Date.now()}`,
                  title: results.structured_idea?.interpreted_concept || form.idea_text.slice(0, 40),
                  one_line_description: results.verdict_reasoning,
                  problem: results.structured_idea?.core_problem,
                  proposed_mechanism: results.recommended_usp?.mechanism_description,
                  gap_analysis: {
                    identified_gap: results.recommended_usp?.why_this_usp,
                    usp: results.recommended_usp?.name,
                    existing_approach: "Standard commercial platforms"
                  },
                  evidence: results.evidence || [],
                  judgment: { saturation_verdict: results.comparison?.overall_saturation || 'HIGH' }
                })}
                className="btn-primary text-xs px-6 py-2.5"
              >
                <span>Open Workspace & Attack Idea</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </button>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

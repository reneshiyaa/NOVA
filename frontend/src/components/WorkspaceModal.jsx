import React, { useState } from 'react';
import { X, ShieldAlert, ExternalLink, Award } from 'lucide-react';
import { challengeIdea } from '../api';

export default function WorkspaceModal({ survivor, onClose }) {
  const [challenging, setChallenging] = useState(false);
  const [adversarialResult, setAdversarialResult] = useState(null);

  if (!survivor) return null;

  const handleChallenge = async () => {
    setChallenging(true);
    try {
      const data = await challengeIdea({
        candidate: survivor,
        gap_analysis: survivor.gap_analysis || {},
        evidence: survivor.evidence || []
      });
      setAdversarialResult(data);
    } catch (err) {
      const detail = err.response?.data?.detail || err.message;
      alert("Adversarial challenge error: " + (typeof detail === 'string' ? detail : JSON.stringify(detail)));
    } finally {
      setChallenging(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/30 backdrop-blur-sm animate-fade-in">
      <div className="glass-panel max-w-4xl w-full p-6 sm:p-8 shadow-2xl relative max-h-[90vh] overflow-y-auto space-y-6 text-[var(--text-primary)]">
        
        {/* CLOSE BUTTON */}
        <button
          onClick={onClose}
          className="absolute top-4 right-4 text-[var(--text-muted)] hover:text-[var(--text-primary)] p-1.5 rounded-xl hover:bg-[var(--input-bg)] transition-colors"
        >
          <X className="w-5 h-5" />
        </button>

        {/* HEADER & SURVIVAL SCORE */}
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3 border-b border-[var(--card-border)] pb-4">
          <div>
            <div className="flex items-center space-x-2 mb-1">
              <span className="px-2.5 py-0.5 rounded-full text-[10px] font-brand font-black uppercase tracking-wider badge-low">
                VERDICT: {survivor.saturation_verdict || survivor.judgment?.saturation_verdict || 'LOW'} SATURATION
              </span>
              <span className="text-xs text-[var(--text-muted)] font-mono">ID: {survivor.id}</span>
            </div>
            <h2 className="text-2xl font-brand font-black text-[var(--text-primary)]">{survivor.title}</h2>
          </div>

          <div className="flex items-center space-x-3 bg-[var(--input-bg)] px-4 py-2 rounded-xl border border-[var(--card-border)]">
            <Award className="w-5 h-5 text-[var(--btn-bg)]" />
            <div>
              <span className="text-[10px] font-ui text-[var(--text-muted)] block font-semibold uppercase">Survival Score</span>
              <span className="text-lg font-black font-brand text-[var(--btn-bg)]">{survivor.survival_score || 88} / 100</span>
            </div>
          </div>
        </div>

        {/* PROBLEM & SOLUTION */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="bg-[var(--input-bg)] p-4 rounded-xl border border-[var(--card-border)] space-y-1">
            <span className="text-[10px] font-ui font-bold text-[var(--text-muted)] uppercase tracking-wider block">Target Problem & Target Users</span>
            <p className="text-xs font-content text-[var(--text-primary)] font-medium">{survivor.problem}</p>
          </div>

          <div className="bg-[var(--card-bg)] p-4 rounded-xl border border-[var(--btn-bg)] space-y-1">
            <span className="text-[10px] font-ui font-bold text-[var(--text-primary)] uppercase tracking-wider block">Proposed Solution Architecture</span>
            <p className="text-xs font-content text-[var(--text-secondary)] font-medium">{survivor.proposed_mechanism || survivor.one_line_description}</p>
          </div>
        </div>

        {/* GAP ANALYSIS & TECHNICAL USP */}
        {survivor.gap_analysis && (
          <div className="space-y-4">
            <h3 className="text-xs font-ui font-extrabold text-[var(--text-primary)] uppercase tracking-wider">Gap Analysis & Verified USP</h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
              <div className="p-4 rounded-xl bg-[var(--input-bg)] border border-[var(--card-border)] space-y-1">
                <span className="text-[10px] font-ui font-bold text-[var(--text-muted)] uppercase block">Existing Solutions Found</span>
                <p className="text-[var(--text-primary)] font-content text-[11px] font-medium">{survivor.gap_analysis.existing_approach}</p>
              </div>

              <div className="p-4 rounded-xl bg-amber-100/70 border border-amber-300 space-y-1">
                <span className="text-[10px] font-ui font-bold text-amber-900 uppercase block">Identified Landscape Gap</span>
                <p className="text-amber-950 font-content text-[11px] font-medium">{survivor.gap_analysis.identified_gap}</p>
              </div>

              <div className="p-4 rounded-xl bg-[var(--card-bg)] border border-[var(--btn-bg)] space-y-1">
                <span className="text-[10px] font-ui font-bold text-[var(--text-primary)] uppercase block">Technical Mechanism USP</span>
                <p className="text-[var(--text-secondary)] font-content text-[11px] font-semibold">{survivor.gap_analysis.usp}</p>
              </div>
            </div>
          </div>
        )}

        {/* RETRIEVED EVIDENCE SOURCES */}
        {survivor.evidence && survivor.evidence.length > 0 && (
          <div className="space-y-3">
            <h3 className="text-xs font-ui font-extrabold text-[var(--text-primary)] uppercase tracking-wider">Retrieved Evidence Sources (GitHub + Web)</h3>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
              {survivor.evidence.map((item, idx) => (
                <a
                  key={idx}
                  href={item.url}
                  target="_blank"
                  rel="noreferrer"
                  className="p-3 rounded-xl bg-[var(--input-bg)] border border-[var(--card-border)] hover:border-[var(--btn-bg)] flex justify-between items-start space-x-2 group transition-all"
                >
                  <div>
                    <span className="text-[9px] font-ui font-bold uppercase px-1.5 py-0.5 rounded bg-[var(--card-bg)] text-[var(--text-primary)] border border-[var(--card-border)] mr-2">
                      {item.source}
                    </span>
                    <span className="font-ui font-bold text-[var(--text-primary)] group-hover:text-[var(--btn-bg)] transition-colors">{item.title}</span>
                    <p className="text-[11px] font-content text-[var(--text-secondary)] line-clamp-1 mt-1 font-medium">{item.description}</p>
                  </div>
                  <ExternalLink className="w-3.5 h-3.5 text-[var(--text-muted)] group-hover:text-[var(--btn-bg)] flex-shrink-0" />
                </a>
              ))}
            </div>
          </div>
        )}

        {/* ADVERSARIAL CHALLENGE ACTION */}
        <div className="pt-4 border-t border-[var(--card-border)] space-y-4">
          <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3">
            <div>
              <h3 className="font-ui font-extrabold text-[var(--text-primary)] text-sm">Section 2.6 Adversarial Challenge Pass</h3>
              <p className="text-xs font-content text-[var(--text-secondary)] font-medium">Attack this idea on feasibility, distinctiveness, recreatability, and problem validity.</p>
            </div>

            <button
              onClick={handleChallenge}
              disabled={challenging}
              className="px-5 py-2.5 rounded-xl text-xs font-brand font-extrabold bg-rose-600 hover:bg-rose-700 text-white flex items-center space-x-2 shadow-md shadow-rose-500/20 transition-all disabled:opacity-50"
            >
              <ShieldAlert className="w-4 h-4" />
              <span>{challenging ? 'ATTACKING IDEA...' : 'CHALLENGE THIS IDEA'}</span>
            </button>
          </div>

          {adversarialResult && (
            <div className="p-5 rounded-xl bg-amber-100/70 border border-amber-300 space-y-3 animate-fade-in">
              <div className="flex justify-between items-center">
                <span className="text-xs font-brand font-bold text-amber-900 uppercase tracking-wider">
                  Adversarial Verdict: {adversarialResult.verdict?.toUpperCase()}
                </span>
                {adversarialResult.feasibility_score && (
                  <span className="text-xs font-mono font-bold text-amber-950">
                    Feasibility: {adversarialResult.feasibility_score}% | Distinctiveness: {adversarialResult.distinctiveness_score}%
                  </span>
                )}
              </div>

              <p className="text-xs font-content text-amber-950 leading-relaxed font-medium">{adversarialResult.reasoning}</p>

              {adversarialResult.revised_concept && (
                <div className="p-3 rounded-lg bg-[var(--card-bg)] border border-amber-300 text-xs space-y-1">
                  <span className="font-ui font-bold text-[var(--btn-bg)] block">Suggested Revised Concept Angle:</span>
                  <p className="text-[var(--text-primary)] font-content font-medium">{adversarialResult.revised_concept.proposed_mechanism}</p>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

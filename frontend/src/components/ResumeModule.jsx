import React, { useState } from 'react';
import { FileText, Sparkles, ArrowLeft, ArrowRight, Upload, AlertTriangle, ShieldCheck, FileUp } from 'lucide-react';
import { auditResumeText, uploadResumeFile } from '../api';

export default function ResumeModule({ onNavigate }) {
  const [mode, setMode] = useState('text');
  const [resumeText, setResumeText] = useState(
    "Experienced Software Developer who worked on an innovative project using machine learning. Led team development and handled communication while improving system performance."
  );
  const [targetRole, setTargetRole] = useState("Full-Stack AI Engineer");
  const [file, setFile] = useState(null);

  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);

  const handleAudit = async (e) => {
    e.preventDefault();
    if (loading) return;
    setLoading(true);
    try {
      if (mode === 'upload' && file) {
        const formData = new FormData();
        formData.append('file', file);
        formData.append('target_role', targetRole);
        const data = await uploadResumeFile(formData);
        setResults(data);
      } else {
        const data = await auditResumeText({
          resume_text: resumeText,
          target_role: targetRole
        });
        setResults(data);
      }
    } catch (err) {
      const detail = err.response?.data?.detail || err.message;
      alert("Resume Audit Error: " + (typeof detail === 'string' ? detail : JSON.stringify(detail)));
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
          NOVA RESUME
        </h1>
        <p className="text-xs sm:text-sm text-[var(--text-secondary)] font-content font-medium">
          Make your resume specific, credible, and differentiated.
        </p>

        <div className="pt-1 flex justify-center">
          <span className="px-3 py-0.5 rounded-full bg-emerald-100 text-emerald-800 border border-emerald-300 text-xs font-ui font-semibold inline-flex items-center space-x-1">
            <ShieldCheck className="w-3.5 h-3.5" />
            <span>Zero-Fabrication Guarantee</span>
          </span>
        </div>
      </div>

      {/* CENTERED FORM CARD */}
      {!loading && !results && (
        <div className="glass-panel p-8 space-y-5 max-w-2xl mx-auto shadow-xs">
          {/* TWO LARGE INPUT CHOICES */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div
              onClick={() => setMode('upload')}
              className={`p-5 rounded-2xl border cursor-pointer transition-all ${
                mode === 'upload'
                  ? 'bg-[var(--card-bg)] border-[var(--btn-bg)] shadow-sm'
                  : 'bg-[var(--input-bg)] border-[var(--card-border)] hover:border-[var(--btn-bg)]'
              }`}
            >
              <div className="flex items-center justify-between mb-2">
                <span className="font-ui font-extrabold text-sm text-[var(--text-primary)]">UPLOAD RESUME</span>
                <FileUp className={`w-4 h-4 ${mode === 'upload' ? 'text-[var(--btn-bg)]' : 'text-[var(--text-muted)]'}`} />
              </div>
              <p className="text-xs font-content text-[var(--text-secondary)] font-medium">PDF / DOCX document file</p>
            </div>

            <div
              onClick={() => setMode('text')}
              className={`p-5 rounded-2xl border cursor-pointer transition-all ${
                mode === 'text'
                  ? 'bg-[var(--card-bg)] border-[var(--btn-bg)] shadow-sm'
                  : 'bg-[var(--input-bg)] border-[var(--card-border)] hover:border-[var(--btn-bg)]'
              }`}
            >
              <div className="flex items-center justify-between mb-2">
                <span className="font-ui font-extrabold text-sm text-[var(--text-primary)]">PASTE RESUME TEXT</span>
                <FileText className={`w-4 h-4 ${mode === 'text' ? 'text-[var(--btn-bg)]' : 'text-[var(--text-muted)]'}`} />
              </div>
              <p className="text-xs font-content text-[var(--text-secondary)] font-medium">Analyze raw text directly</p>
            </div>
          </div>

          <form onSubmit={handleAudit} className="space-y-5">
            <div>
              <label className="block text-xs font-ui font-bold text-[var(--text-primary)] uppercase tracking-wider mb-2">
                Target Role Alignment
              </label>
              <input
                type="text"
                value={targetRole}
                onChange={(e) => setTargetRole(e.target.value)}
                placeholder="e.g. Senior Full-Stack Engineer, AI Systems Architect"
                className="font-content"
                required
              />
            </div>

            {mode === 'upload' ? (
              <div>
                <label className="block text-xs font-ui font-bold text-[var(--text-primary)] uppercase tracking-wider mb-2">
                  Upload PDF or DOCX File
                </label>
                <div className="p-8 border-2 border-dashed border-[var(--card-border)] hover:border-[var(--btn-bg)] rounded-2xl bg-[var(--input-bg)] text-center space-y-3 cursor-pointer transition-colors">
                  <Upload className="w-7 h-7 text-[var(--btn-bg)] mx-auto" />
                  <p className="text-xs font-content font-medium text-[var(--text-primary)]">Click or drag PDF/DOCX file here</p>
                  <input
                    type="file"
                    accept=".pdf,.docx,.txt"
                    onChange={(e) => setFile(e.target.files[0])}
                    className="w-full text-xs font-content text-[var(--text-secondary)]"
                    required
                  />
                </div>
              </div>
            ) : (
              <div>
                <label className="block text-xs font-ui font-bold text-[var(--text-primary)] uppercase tracking-wider mb-2">
                  Paste Resume Content
                </label>
                <textarea
                  rows={5}
                  value={resumeText}
                  onChange={(e) => setResumeText(e.target.value)}
                  placeholder="Paste full resume content..."
                  className="font-content"
                  required
                />
              </div>
            )}

            <div className="pt-2 flex justify-center">
              <button type="submit" disabled={loading} className="btn-primary w-full sm:w-auto font-brand disabled:opacity-50">
                <span>{loading ? 'AUDITING RESUME...' : 'AUDIT RESUME'}</span>
                <ArrowRight className="w-4 h-4" />
              </button>
            </div>
          </form>
        </div>
      )}

      {/* PROCESSING STATE */}
      {loading && (
        <div className="glass-panel p-10 text-center max-w-md mx-auto space-y-4 animate-fade-in shadow-xs">
          <div className="relative w-14 h-14 mx-auto flex items-center justify-center">
            <div className="absolute inset-0 rounded-full border-4 border-pink-200 border-t-[var(--btn-bg)] animate-spin" />
            <FileText className="w-6 h-6 text-[var(--btn-bg)]" />
          </div>
          <h3 className="text-base font-ui font-extrabold text-[var(--text-primary)]">Auditing Genericness & Specificity</h3>
          <p className="text-xs text-[var(--text-secondary)] font-mono">Scanning for unquantified buzzwords & role alignment gaps...</p>
        </div>
      )}

      {/* RESULTS STATE */}
      {results && results.audit && !loading && (
        <div className="space-y-6 animate-fade-in">
          <div className="flex justify-between items-center">
            <h2 className="text-xl font-ui font-extrabold text-[var(--text-primary)]">Resume Differentiation Audit</h2>
            <button onClick={() => setResults(null)} className="btn-secondary text-xs font-ui">
              ← New Audit
            </button>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
            <div className="glass-panel p-6 flex flex-col justify-center items-center text-center shadow-xs">
              <span className="text-xs font-ui font-bold text-[var(--text-muted)] uppercase tracking-wider">Distinctiveness Score</span>
              <div className="text-4xl font-black font-brand text-[var(--btn-bg)] mt-2">
                {results.audit.distinctiveness_score} / 100
              </div>
              <span className="text-xs font-content text-[var(--text-secondary)] mt-1 font-medium">Based on specificity & evidence grounding</span>
            </div>

            <div className="md:col-span-2 glass-panel p-6 flex flex-col justify-center space-y-1 shadow-xs">
              <h3 className="font-ui font-bold text-[var(--text-primary)] text-sm">Overall Audit Assessment</h3>
              <p className="text-xs font-content text-[var(--text-secondary)] leading-relaxed font-medium">{results.audit.overall_assessment}</p>
            </div>
          </div>

          {/* FLAGGED GENERIC PHRASES */}
          <div className="glass-panel p-6 space-y-4 shadow-xs">
            <div className="flex items-center space-x-2">
              <AlertTriangle className="w-4 h-4 text-amber-600" />
              <h3 className="font-ui font-extrabold text-[var(--text-primary)] text-base">Flagged Generic Phrases & Structural Rewrites</h3>
            </div>

            <div className="space-y-3">
              {results.audit.flagged_phrases?.map((item, idx) => (
                <div key={idx} className="p-4 rounded-xl bg-[var(--input-bg)] border border-[var(--card-border)] space-y-2">
                  <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-2">
                    <span className="text-xs font-mono font-bold text-rose-800 bg-rose-100 px-2.5 py-0.5 rounded border border-rose-300">
                      "{item.phrase}"
                    </span>
                    <span className="text-[10px] font-ui uppercase font-bold px-2 py-0.5 rounded bg-[var(--card-bg)] text-[var(--text-primary)] border border-[var(--card-border)]">
                      {item.section} Section
                    </span>
                  </div>

                  <p className="text-xs font-content text-[var(--text-primary)]"><strong>Why Flagged:</strong> {item.reason}</p>

                  <div className="p-3 rounded-lg bg-[var(--card-bg)] border border-[var(--btn-bg)] text-xs text-[var(--text-primary)]">
                    <strong className="block text-[10px] font-ui text-[var(--btn-bg)] uppercase tracking-wider font-bold mb-0.5">Suggested Structural Format (Zero Fabrication):</strong>
                    <code className="text-xs font-mono text-[var(--text-primary)] font-semibold">{item.suggested_structure}</code>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* ROLE ALIGNMENT */}
          {results.audit.role_alignment && (
            <div className="glass-panel p-6 space-y-4 shadow-xs">
              <h3 className="font-ui font-extrabold text-[var(--text-primary)] text-base">Role Alignment Analysis ({results.audit.role_alignment.target_role})</h3>
              
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div className="bg-[var(--input-bg)] p-4 rounded-xl border border-[var(--card-border)] space-y-2">
                  <span className="text-xs font-ui font-bold text-[var(--text-muted)] uppercase block tracking-wider">Missing Industry Keywords</span>
                  <div className="flex flex-wrap gap-1.5">
                    {results.audit.role_alignment.missing_keywords?.map((kw, i) => (
                      <span key={i} className="px-2.5 py-0.5 rounded text-xs font-mono bg-amber-100 text-amber-900 border border-amber-300 font-bold">
                        + {kw}
                      </span>
                    ))}
                  </div>
                </div>

                <div className="bg-[var(--input-bg)] p-4 rounded-xl border border-[var(--card-border)] space-y-2">
                  <span className="text-xs font-ui font-bold text-[var(--text-muted)] uppercase block tracking-wider">Actionable Guidance</span>
                  <ul className="list-disc list-inside text-xs font-content text-[var(--text-secondary)] space-y-1 font-medium">
                    {results.audit.role_alignment.recommendations?.map((rec, i) => (
                      <li key={i}>{rec}</li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

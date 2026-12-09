import React, { useState } from 'react';
import { Presentation, Download, ArrowLeft, ArrowRight, ChevronLeft, ChevronRight, Users, Palette, ExternalLink } from 'lucide-react';
import { processPitch, exportPitchPPTX } from '../api';

const PREVIEW_THEME_STYLES = {
  pink: {
    bg: 'bg-[#fdf2f4]',
    border: 'border-[#f4cbd8]',
    title: 'text-[#702646]',
    subtitle: 'text-[#b8336a]',
    text: 'text-[#2d1420]',
    muted: 'text-[#735062]',
    bullet: 'bg-[#b8336a]',
    cardBg: 'bg-white',
    badgeBg: 'bg-[#b8336a]',
    badgeText: 'text-white'
  },
  green: {
    bg: 'bg-[#f4f9f6]',
    border: 'border-[#cce3d6]',
    title: 'text-[#1b4332]',
    subtitle: 'text-[#2d6a4f]',
    text: 'text-[#18261e]',
    muted: 'text-[#526e5e]',
    bullet: 'bg-[#2d6a4f]',
    cardBg: 'bg-white',
    badgeBg: 'bg-[#2d6a4f]',
    badgeText: 'text-white'
  },
  purple: {
    bg: 'bg-[#f8f5fc]',
    border: 'border-[#dcd2ec]',
    title: 'text-[#44266e]',
    subtitle: 'text-[#7242b2]',
    text: 'text-[#201430]',
    muted: 'text-[#68587e]',
    bullet: 'bg-[#7242b2]',
    cardBg: 'bg-white',
    badgeBg: 'bg-[#7242b2]',
    badgeText: 'text-white'
  },
  blue: {
    bg: 'bg-[#f2f7fc]',
    border: 'border-[#cadeef]',
    title: 'text-[#143055]',
    subtitle: 'text-[#2c69af]',
    text: 'text-[#0f1e34]',
    muted: 'text-[#556c8a]',
    bullet: 'bg-[#2c69af]',
    cardBg: 'bg-white',
    badgeBg: 'bg-[#2c69af]',
    badgeText: 'text-white'
  },
  peach: {
    bg: 'bg-[#fef6f0]',
    border: 'border-[#f7dac8]',
    title: 'text-[#602a12]',
    subtitle: 'text-[#b95023]',
    text: 'text-[#2a1810]',
    muted: 'text-[#805846]',
    bullet: 'bg-[#b95023]',
    cardBg: 'bg-white',
    badgeBg: 'bg-[#b95023]',
    badgeText: 'text-white'
  },
  orange: {
    bg: 'bg-[#fef6f0]',
    border: 'border-[#f7dac8]',
    title: 'text-[#602a12]',
    subtitle: 'text-[#b95023]',
    text: 'text-[#2a1810]',
    muted: 'text-[#805846]',
    bullet: 'bg-[#b95023]',
    cardBg: 'bg-white',
    badgeBg: 'bg-[#b95023]',
    badgeText: 'text-white'
  },
  minimal: {
    bg: 'bg-[#fafaf8]',
    border: 'border-[#e2e8f0]',
    title: 'text-[#0f172a]',
    subtitle: 'text-[#4f46e5]',
    text: 'text-[#0f172a]',
    muted: 'text-[#475569]',
    bullet: 'bg-[#4f46e5]',
    cardBg: 'bg-white',
    badgeBg: 'bg-[#0f172a]',
    badgeText: 'text-white'
  }
};

export default function PitchModule({ onNavigate }) {
  const [form, setForm] = useState({
    competition: 'Global AI Innovation Challenge',
    domain: 'Artificial Intelligence',
    team_members: 'Aarav, Riya, Karan, Meera',
    color_theme: 'pink',
    team_size: '4 members',
    presenters: '2 presenters',
    presentation_time: '5 minutes',
    slide_count: 8,
    prototype_required: 'Yes',
    research_required: 'Yes',
    focus: 'technical',
    project_name: ''
  });

  const [loading, setLoading] = useState(false);
  const [exporting, setExporting] = useState(false);
  const [results, setResults] = useState(null);
  const [activeSlideIndex, setActiveSlideIndex] = useState(0);

  const currentThemeStyle = PREVIEW_THEME_STYLES[results?.color_theme || form.color_theme] || PREVIEW_THEME_STYLES.pink;

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (loading) return;

    setLoading(true);

    try {
      const data = await processPitch(form);
      setResults(data);
      setActiveSlideIndex(0);
    } catch (err) {
      const detail = err.response?.data?.detail || err.message;
      alert("Pitch Generation Error: " + (typeof detail === 'string' ? detail : JSON.stringify(detail)));
    } finally {
      setLoading(false);
    }
  };

  const handleExportPPTX = async () => {
    if (!results || !results.slides) return;
    setExporting(true);
    try {
      const blobData = await exportPitchPPTX({
        project_name: results.concept?.title || form.project_name || 'NOVA_Pitch',
        slides: results.slides,
        team_members: form.team_members || results.team_members || 'Aarav, Riya, Karan, Meera',
        color_theme: form.color_theme || results.color_theme || 'pink',
        competition: form.competition || results.competition || 'Global AI Innovation Challenge',
        domain: form.domain || results.domain || 'Artificial Intelligence'
      });
      const url = window.URL.createObjectURL(new Blob([blobData]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `NOVA_Pitch_${(results.concept?.title || 'Deck').replace(/\s+/g, '_')}.pptx`);
      document.body.appendChild(link);
      link.click();
      link.parentNode.removeChild(link);
    } catch (err) {
      const detail = err.response?.data?.detail || err.message;
      alert("Export PPTX Failed: " + (typeof detail === 'string' ? detail : JSON.stringify(detail)));
    } finally {
      setExporting(false);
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
          NOVA PITCH
        </h1>
        <p className="text-xs sm:text-sm text-[var(--text-secondary)] font-content font-medium">
          Turn a validated idea into a competition-ready pitch deck.
        </p>
      </div>

      {/* CENTERED FORM CARD */}
      {!loading && !results && (
        <div className="glass-panel p-8 space-y-5 max-w-2xl mx-auto shadow-xs">
          <form onSubmit={handleSubmit} className="space-y-5">
            {/* ROW 1: Competition & Domain */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-ui font-bold text-[var(--text-primary)] uppercase tracking-wider mb-2">
                  Competition Brief
                </label>
                <input
                  type="text"
                  value={form.competition}
                  onChange={(e) => setForm({ ...form, competition: e.target.value })}
                  className="font-content"
                  required
                />
              </div>

              <div>
                <label className="block text-xs font-ui font-bold text-[var(--text-primary)] uppercase tracking-wider mb-2">
                  Domain
                </label>
                <input
                  type="text"
                  value={form.domain}
                  onChange={(e) => setForm({ ...form, domain: e.target.value })}
                  className="font-content"
                  required
                />
              </div>
            </div>

            {/* ROW 2: Team Member Names & Color Theme */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 bg-[var(--input-bg)] p-4 rounded-xl border border-[var(--card-border)]">
              <div>
                <label className="flex items-center space-x-1.5 text-xs font-ui font-bold text-[var(--text-primary)] uppercase tracking-wider mb-2">
                  <Users className="w-3.5 h-3.5 text-[var(--btn-bg)]" />
                  <span>Team Member Names</span>
                </label>
                <input
                  type="text"
                  placeholder="Enter team member names (e.g. Aarav, Riya, Karan, Meera)"
                  value={form.team_members}
                  onChange={(e) => setForm({ ...form, team_members: e.target.value })}
                  className="font-content"
                  required
                />
                <p className="text-[10px] font-content text-[var(--text-secondary)] mt-1">Enter team members to display on Title & Thank You slides</p>
              </div>

              <div>
                <label className="flex items-center space-x-1.5 text-xs font-ui font-bold text-[var(--text-primary)] uppercase tracking-wider mb-2">
                  <Palette className="w-3.5 h-3.5 text-[var(--btn-bg)]" />
                  <span>PPT Color Theme</span>
                </label>
                <select
                  value={form.color_theme}
                  onChange={(e) => setForm({ ...form, color_theme: e.target.value })}
                  className="font-content"
                >
                  <option value="pink">🌸 Pastel Pink</option>
                  <option value="green">🌿 Pastel Green</option>
                  <option value="purple">💜 Pastel Purple</option>
                  <option value="blue">🩵 Pastel Blue</option>
                  <option value="peach">🍑 Pastel Peach</option>
                  <option value="minimal">🤍 Minimal Light</option>
                </select>
                <p className="text-[10px] font-content text-[var(--text-secondary)] mt-1">Select soft pastel theme for downloadable presentation</p>
              </div>
            </div>

            {/* ROW 3: Slide Count, Time, Focus */}
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <div>
                <label className="block text-xs font-ui font-bold text-[var(--text-primary)] uppercase tracking-wider mb-2">
                  Number of Slides
                </label>
                <input
                  type="number"
                  min={4}
                  max={20}
                  value={form.slide_count}
                  onChange={(e) => setForm({ ...form, slide_count: parseInt(e.target.value) || 8 })}
                  className="font-mono font-bold"
                  required
                />
              </div>

              <div>
                <label className="block text-xs font-ui font-bold text-[var(--text-primary)] uppercase tracking-wider mb-2">
                  Presentation Time
                </label>
                <select
                  value={form.presentation_time}
                  onChange={(e) => setForm({ ...form, presentation_time: e.target.value })}
                  className="font-content"
                >
                  <option value="3 minutes">3 Minutes</option>
                  <option value="5 minutes">5 Minutes</option>
                  <option value="10 minutes">10 Minutes</option>
                </select>
              </div>

              <div>
                <label className="block text-xs font-ui font-bold text-[var(--text-primary)] uppercase tracking-wider mb-2">
                  Focus
                </label>
                <select
                  value={form.focus}
                  onChange={(e) => setForm({ ...form, focus: e.target.value })}
                  className="font-content"
                >
                  <option value="technical">Technical Focus</option>
                  <option value="business">Business Focus</option>
                  <option value="balanced">Balanced Focus</option>
                </select>
              </div>
            </div>

            {/* ROW 4: Presenters, Prototype, Project Name */}
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <div>
                <label className="block text-xs font-ui font-bold text-[var(--text-primary)] uppercase tracking-wider mb-2">
                  Team Size Label
                </label>
                <input
                  type="text"
                  value={form.team_size}
                  onChange={(e) => setForm({ ...form, team_size: e.target.value })}
                  className="font-content"
                />
              </div>

              <div>
                <label className="block text-xs font-ui font-bold text-[var(--text-primary)] uppercase tracking-wider mb-2">
                  Prototype Required?
                </label>
                <select
                  value={form.prototype_required}
                  onChange={(e) => setForm({ ...form, prototype_required: e.target.value })}
                  className="font-content"
                >
                  <option value="Yes">Yes</option>
                  <option value="No">No</option>
                </select>
              </div>

              <div>
                <label className="block text-xs font-ui font-bold text-[var(--text-primary)] uppercase tracking-wider mb-2">
                  Project Name (Optional)
                </label>
                <input
                  type="text"
                  placeholder="Auto-generated if blank"
                  value={form.project_name}
                  onChange={(e) => setForm({ ...form, project_name: e.target.value })}
                  className="font-content"
                />
              </div>
            </div>

            <div className="pt-2 flex justify-center">
              <button type="submit" className="btn-primary w-full sm:w-auto font-brand">
                <span>GENERATE PITCH DECK ({form.slide_count} SLIDES)</span>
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
            <div className="absolute inset-0 rounded-full border-4 border-orange-200 border-t-[var(--btn-bg)] animate-spin" />
            <Presentation className="w-6 h-6 text-[var(--btn-bg)]" />
          </div>
          <h3 className="text-base font-extrabold text-[var(--text-primary)]">Generating {form.slide_count} Competition-Ready Presentation Slides</h3>
          <p className="text-xs text-[var(--text-secondary)] font-mono">Building cover, visual diagrams, gap analysis & thank you slide...</p>
        </div>
      )}

      {/* RESULTS STATE */}
      {results && !loading && (
        <div className="space-y-6 animate-fade-in">
          <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 glass-panel p-5 shadow-xs">
            <div>
              <div className="flex items-center space-x-3">
                <h2 className="text-xl font-brand font-extrabold text-[var(--text-primary)]">{results.concept?.title}</h2>
                <span className="px-2.5 py-0.5 rounded-full text-[10px] font-ui font-black uppercase tracking-wider bg-[var(--input-bg)] text-[var(--text-primary)] border border-[var(--card-border)]">
                  EXACT {results.actual_generated_slide_count} SLIDES
                </span>
                <span className="px-2.5 py-0.5 rounded-full text-[10px] font-ui font-black uppercase tracking-wider bg-rose-100 text-rose-800 border border-rose-300">
                  THEME: {(results.color_theme || form.color_theme).toUpperCase()}
                </span>
              </div>
              <p className="text-xs font-content text-[var(--text-secondary)] font-medium mt-0.5">{results.concept?.one_line_description}</p>
            </div>

            <div className="flex items-center space-x-3">
              <button onClick={() => setResults(null)} className="btn-secondary text-xs font-ui">
                ← New Pitch
              </button>

              <button
                onClick={handleExportPPTX}
                disabled={exporting}
                className="btn-primary text-xs font-brand"
              >
                <Download className="w-4 h-4" />
                <span>{exporting ? 'EXPORTING PPTX...' : 'DOWNLOAD PPTX'}</span>
              </button>
            </div>
          </div>

          {/* SLIDE PREVIEW CAROUSEL CARD */}
          <div className={`p-8 space-y-6 min-h-[420px] flex flex-col justify-between relative overflow-hidden rounded-2xl border transition-colors shadow-lg ${currentThemeStyle.bg} ${currentThemeStyle.border}`}>
            <div className={`flex justify-between items-center border-b pb-3 ${currentThemeStyle.border}`}>
              <span className={`text-xs font-mono font-bold uppercase tracking-widest ${currentThemeStyle.subtitle}`}>
                SLIDE {activeSlideIndex + 1} OF {results.slides.length} — {(results.slides[activeSlideIndex]?.slide_type || 'content').toUpperCase()}
              </span>
              <span className={`text-xs font-ui ${currentThemeStyle.muted}`}>16:9 Competition Widescreen Presentation</span>
            </div>

            {results.slides[activeSlideIndex] && (
              <div className="space-y-5 my-auto">
                <h3 className={`text-2xl sm:text-3xl font-brand font-extrabold tracking-tight ${currentThemeStyle.title}`}>
                  {results.slides[activeSlideIndex].title}
                </h3>

                {results.slides[activeSlideIndex].subtitle && (
                  <p className={`text-sm font-content italic font-medium ${currentThemeStyle.subtitle}`}>
                    "{results.slides[activeSlideIndex].subtitle}"
                  </p>
                )}

                {activeSlideIndex === 0 && (
                  <div className={`p-5 rounded-xl border shadow-xs space-y-2 ${currentThemeStyle.cardBg} ${currentThemeStyle.border}`}>
                    <p className={`text-xs font-ui font-bold uppercase tracking-wider ${currentThemeStyle.subtitle}`}>Cover Title Slide</p>
                    <p className={`text-base font-content font-bold ${currentThemeStyle.text}`}>
                      <span className={`font-semibold ${currentThemeStyle.muted}`}>Team Members:</span> {form.team_members || results.team_members}
                    </p>
                    <p className={`text-xs font-content ${currentThemeStyle.muted}`}>
                      <span className="font-semibold">Competition:</span> {form.competition} | <span className="font-semibold">Domain:</span> {form.domain}
                    </p>
                  </div>
                )}

                {activeSlideIndex === results.slides.length - 1 && (
                  <div className={`p-8 rounded-xl border shadow-xs text-center space-y-3 ${currentThemeStyle.cardBg} ${currentThemeStyle.border}`}>
                    <h4 className={`text-3xl sm:text-4xl font-brand font-extrabold ${currentThemeStyle.title}`}>THANK YOU</h4>
                    <p className={`text-base font-content font-bold ${currentThemeStyle.text}`}>{results.concept?.title}</p>
                    <p className={`text-sm font-content ${currentThemeStyle.muted}`}>Team: {form.team_members || results.team_members}</p>
                    <p className={`text-xs font-content italic font-medium ${currentThemeStyle.subtitle}`}>Questions & Pitch Discussion</p>
                  </div>
                )}

                {activeSlideIndex > 0 && activeSlideIndex < results.slides.length - 1 && (
                  <div className={`p-6 rounded-xl border shadow-xs ${currentThemeStyle.cardBg} ${currentThemeStyle.border}`}>
                    <ul className="space-y-3">
                      {results.slides[activeSlideIndex].bullets?.map((bullet, idx) => (
                        <li key={idx} className={`flex items-start space-x-3 text-sm font-content font-medium ${currentThemeStyle.text}`}>
                          <span className={`w-2.5 h-2.5 rounded-full mt-1.5 flex-shrink-0 ${currentThemeStyle.bullet}`} />
                          <span>{bullet}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {results.slides[activeSlideIndex].evidence_citation && (
                  <div className={`mt-3 p-3 rounded-xl border text-xs font-content flex items-center space-x-2 ${currentThemeStyle.cardBg} ${currentThemeStyle.border} ${currentThemeStyle.muted}`}>
                    <ExternalLink className={`w-3.5 h-3.5 flex-shrink-0 ${currentThemeStyle.subtitle}`} />
                    <span><strong className="font-ui uppercase text-[10px]">Evidence Citation:</strong> {results.slides[activeSlideIndex].evidence_citation}</span>
                  </div>
                )}
              </div>
            )}

            <div className={`flex justify-between items-center border-t pt-3 ${currentThemeStyle.border}`}>
              <button
                onClick={() => setActiveSlideIndex(Math.max(0, activeSlideIndex - 1))}
                disabled={activeSlideIndex === 0}
                className={`btn-secondary text-xs font-ui disabled:opacity-40 ${currentThemeStyle.text}`}
              >
                <ChevronLeft className="w-4 h-4" />
                <span>Previous</span>
              </button>

              <div className="flex space-x-1.5">
                {results.slides.map((_, idx) => (
                  <button
                    key={idx}
                    onClick={() => setActiveSlideIndex(idx)}
                    className={`h-2 rounded-full transition-all ${
                      activeSlideIndex === idx ? `${currentThemeStyle.bullet} w-6` : 'bg-slate-300 hover:bg-slate-400 w-2'
                    }`}
                  />
                ))}
              </div>

              <button
                onClick={() => setActiveSlideIndex(Math.min(results.slides.length - 1, activeSlideIndex + 1))}
                disabled={activeSlideIndex === results.slides.length - 1}
                className={`btn-secondary text-xs font-ui disabled:opacity-40 ${currentThemeStyle.text}`}
              >
                <span>Next</span>
                <ChevronRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

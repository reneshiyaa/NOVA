import React, { useState } from 'react';
import { X, Key, CheckCircle, Save } from 'lucide-react';
import { saveSettings } from '../api';

export default function SettingsModal({ isOpen, onClose, providerInfo, onSettingsUpdated }) {
  const [form, setForm] = useState({
    anthropic_api_key: '',
    openai_api_key: '',
    gemini_api_key: '',
    serper_api_key: '',
    tavily_api_key: '',
    github_token: '',
    provider_preference: providerInfo?.provider_preference || 'auto'
  });
  const [saving, setSaving] = useState(false);

  if (!isOpen) return null;

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSaving(true);
    try {
      await saveSettings(form);
      await onSettingsUpdated();
      onClose();
    } catch (err) {
      const detail = err.response?.data?.detail || err.message;
      alert("Failed to update settings: " + (typeof detail === 'string' ? detail : JSON.stringify(detail)));
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/30 backdrop-blur-sm animate-fade-in">
      <div className="glass-panel max-w-lg w-full p-6 shadow-2xl relative text-[var(--text-primary)]">
        <button
          onClick={onClose}
          className="absolute top-4 right-4 text-[var(--text-muted)] hover:text-[var(--text-primary)] p-1.5 rounded-lg hover:bg-[var(--input-bg)] transition-colors"
        >
          <X className="w-5 h-5" />
        </button>

        <div className="flex items-center space-x-3 mb-6">
          <div className="w-10 h-10 rounded-xl bg-[var(--input-bg)] border border-[var(--card-border)] flex items-center justify-center text-[var(--btn-bg)]">
            <Key className="w-5 h-5" />
          </div>
          <div>
            <h2 className="text-lg font-brand font-bold text-[var(--text-primary)]">Engine API Configuration</h2>
            <p className="text-xs text-[var(--text-secondary)] font-content font-medium">Configure LLM providers, search API keys, or use built-in offline mock mode.</p>
          </div>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4 font-content">
          <div>
            <label className="block text-xs font-ui font-bold text-[var(--text-primary)] uppercase tracking-wider mb-1.5">Provider Preference</label>
            <select
              value={form.provider_preference}
              onChange={(e) => setForm({ ...form, provider_preference: e.target.value })}
            >
              <option value="local_offline">NOVA Local Offline Engine (Active - 0% Cloud Dependency)</option>
              <option value="auto">Auto (Local Offline Heuristics)</option>
            </select>
          </div>

          <div className="space-y-3 pt-2 border-t border-[var(--card-border)]">
            <div>
              <div className="flex justify-between items-center mb-1">
                <label className="text-xs font-ui font-bold text-[var(--text-primary)]">Anthropic API Key</label>
                {providerInfo?.has_anthropic_key && <span className="text-[10px] text-emerald-800 font-ui font-bold flex items-center gap-1"><CheckCircle className="w-3 h-3"/> Active</span>}
              </div>
              <input
                type="password"
                placeholder="sk-ant-..."
                value={form.anthropic_api_key}
                onChange={(e) => setForm({ ...form, anthropic_api_key: e.target.value })}
                className="font-mono"
              />
            </div>

            <div>
              <div className="flex justify-between items-center mb-1">
                <label className="text-xs font-ui font-bold text-[var(--text-primary)]">OpenAI API Key</label>
                {providerInfo?.has_openai_key && <span className="text-[10px] text-emerald-800 font-ui font-bold flex items-center gap-1"><CheckCircle className="w-3 h-3"/> Active</span>}
              </div>
              <input
                type="password"
                placeholder="sk-..."
                value={form.openai_api_key}
                onChange={(e) => setForm({ ...form, openai_api_key: e.target.value })}
                className="font-mono"
              />
            </div>

            <div>
              <div className="flex justify-between items-center mb-1">
                <label className="text-xs font-ui font-bold text-[var(--text-primary)]">Google Gemini API Key</label>
                {providerInfo?.has_gemini_key && <span className="text-[10px] text-emerald-800 font-ui font-bold flex items-center gap-1"><CheckCircle className="w-3 h-3"/> Active</span>}
              </div>
              <input
                type="password"
                placeholder="AIzaSy..."
                value={form.gemini_api_key}
                onChange={(e) => setForm({ ...form, gemini_api_key: e.target.value })}
                className="font-mono"
              />
            </div>

            <div className="grid grid-cols-2 gap-3 pt-2">
              <div>
                <label className="block text-xs font-ui font-bold text-[var(--text-primary)] mb-1">Serper / Tavily API Key</label>
                <input
                  type="password"
                  placeholder="Web search key"
                  value={form.serper_api_key}
                  onChange={(e) => setForm({ ...form, serper_api_key: e.target.value })}
                  className="font-mono"
                />
              </div>

              <div>
                <label className="block text-xs font-ui font-bold text-[var(--text-primary)] mb-1">GitHub Personal Token</label>
                <input
                  type="password"
                  placeholder="ghp_..."
                  value={form.github_token}
                  onChange={(e) => setForm({ ...form, github_token: e.target.value })}
                  className="font-mono"
                />
              </div>
            </div>
          </div>

          <div className="pt-4 flex justify-end space-x-3">
            <button
              type="button"
              onClick={onClose}
              className="btn-secondary text-xs"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={saving}
              className="btn-primary text-xs"
            >
              <Save className="w-3.5 h-3.5" />
              <span>{saving ? 'Saving...' : 'Save Configuration'}</span>
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}

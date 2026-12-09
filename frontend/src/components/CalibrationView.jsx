import React, { useState, useEffect } from 'react';
import { ShieldCheck, ArrowLeft, RefreshCw, CheckCircle2, XCircle, Layers } from 'lucide-react';
import { runCalibration } from '../api';

export default function CalibrationView({ onNavigate }) {
  const [loading, setLoading] = useState(false);
  const [report, setReport] = useState(null);

  const handleRunCalibration = async () => {
    if (loading) return;
    setLoading(true);
    try {
      const data = await runCalibration();
      setReport(data);
    } catch (err) {
      const detail = err.response?.data?.detail || err.message;
      alert("Calibration Run Error: " + (typeof detail === 'string' ? detail : JSON.stringify(detail)));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    handleRunCalibration();
  }, []);

  return (
    <div className="space-y-10 animate-fade-in max-w-[1280px] mx-auto py-4">
      {/* PAGE HERO HEADER */}
      <div className="text-center space-y-3 max-w-2xl mx-auto">
        <button
          onClick={() => onNavigate('home')}
          className="text-xs font-ui font-semibold text-[var(--text-secondary)] hover:text-[var(--text-primary)] inline-flex items-center space-x-1 mb-1 transition-colors"
        >
          <ArrowLeft className="w-3.5 h-3.5" />
          <span>Back to Home</span>
        </button>

        <h1 className="text-3xl sm:text-4xl font-brand font-extrabold text-[var(--text-primary)] tracking-tight">
          CORE ENGINE CALIBRATION
        </h1>
        <p className="text-xs sm:text-sm text-[var(--text-secondary)] font-content font-medium">
          Standalone benchmark matrix running 10 ground-truth test cases before downstream execution.
        </p>

        <div className="pt-2 flex justify-center">
          <button
            onClick={handleRunCalibration}
            disabled={loading}
            className="btn-primary text-xs font-ui py-2.5 px-5 disabled:opacity-50"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
            <span>{loading ? 'Executing Suite...' : 'Re-Run Calibration Suite'}</span>
          </button>
        </div>
      </div>

      {/* SUMMARY METRIC CARDS */}
      {report && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="glass-panel p-6 shadow-xs">
            <span className="text-xs font-ui text-[var(--text-muted)] font-bold uppercase tracking-wider">Engine Status</span>
            <div className="mt-2">
              <span className={`px-3 py-1 rounded-full text-xs font-brand font-black uppercase tracking-wider ${
                report.status === 'CALIBRATED' ? 'bg-emerald-100 text-emerald-800 border border-emerald-300' : 'bg-rose-100 text-rose-800 border border-rose-300'
              }`}>
                {report.status}
              </span>
            </div>
          </div>

          <div className="glass-panel p-6 shadow-xs">
            <span className="text-xs font-ui text-[var(--text-muted)] font-bold uppercase tracking-wider">Accuracy Score</span>
            <p className="text-3xl font-black font-brand text-[var(--btn-bg)] mt-1">{report.accuracy_percentage}%</p>
          </div>

          <div className="glass-panel p-6 shadow-xs">
            <span className="text-xs font-ui text-[var(--text-muted)] font-bold uppercase tracking-wider">Passed Test Cases</span>
            <p className="text-3xl font-black font-brand text-[var(--text-primary)] mt-1">{report.correct_predictions} / {report.total_benchmark_ideas}</p>
          </div>

          <div className="glass-panel p-6 shadow-xs">
            <span className="text-xs font-ui text-[var(--text-muted)] font-bold uppercase tracking-wider">Latency</span>
            <p className="text-3xl font-black font-brand text-[var(--text-secondary)] mt-1">{report.execution_time_seconds}s</p>
          </div>
        </div>
      )}

      {/* BENCHMARK TEST CASES BREAKDOWN */}
      {report && (
        <div className="space-y-6">
          <h2 className="text-xl font-ui font-extrabold text-[var(--text-primary)] flex items-center gap-2">
            <Layers className="w-5 h-5 text-[var(--btn-bg)]" />
            <span>10 Benchmark Test Cases Breakdown</span>
          </h2>

          <div className="grid grid-cols-1 gap-4">
            {report.benchmark_results.map((item) => (
              <div
                key={item.id}
                className={`glass-panel p-6 border transition-all shadow-xs ${
                  item.is_correct
                    ? 'border-emerald-300 bg-[var(--card-bg)]'
                    : 'border-rose-300 bg-rose-50/50'
                }`}
              >
                <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
                  <div className="space-y-1.5">
                    <div className="flex items-center space-x-3">
                      {item.is_correct ? (
                        <CheckCircle2 className="w-5 h-5 text-emerald-700 flex-shrink-0" />
                      ) : (
                        <XCircle className="w-5 h-5 text-rose-700 flex-shrink-0" />
                      )}
                      <h3 className="font-ui font-bold text-[var(--text-primary)] text-base">{item.title}</h3>
                    </div>
                    <p className="text-xs font-content text-[var(--text-secondary)] pl-8 font-medium">{item.reasoning}</p>
                  </div>

                  <div className="flex items-center space-x-4 text-xs pl-8 md:pl-0 flex-shrink-0">
                    <div className="text-right">
                      <span className="text-[10px] font-ui text-[var(--text-muted)] block uppercase tracking-wider font-bold">Expected</span>
                      <span className={`font-brand font-extrabold ${item.expected === 'high' ? 'text-rose-700' : 'text-emerald-700'}`}>
                        {item.expected.toUpperCase()}
                      </span>
                    </div>

                    <div className="text-right">
                      <span className="text-[10px] font-ui text-[var(--text-muted)] block uppercase tracking-wider font-bold">Predicted</span>
                      <span className={`font-brand font-extrabold ${item.predicted === 'high' ? 'text-rose-700' : 'text-emerald-700'}`}>
                        {item.predicted.toUpperCase()}
                      </span>
                    </div>
                  </div>
                </div>

                <div className="mt-4 pt-3 border-t border-[var(--card-border)] flex flex-wrap gap-4 text-xs font-content text-[var(--text-muted)] font-medium">
                  <span>Problem Overlap: <strong className="text-[var(--text-primary)] font-ui">{item.problem_overlap}</strong></span>
                  <span>Mechanism Overlap: <strong className="text-[var(--text-primary)] font-ui">{item.mechanism_overlap}</strong></span>
                  <span>Target User Overlap: <strong className="text-[var(--text-primary)] font-ui">{item.target_user_overlap}</strong></span>
                  <span>Retrieved Evidence: <strong className="text-emerald-800 font-ui">{item.evidence_count} sources</strong></span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

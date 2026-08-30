import React, { useEffect, useState } from 'react';
import { BarChart2, AlertTriangle, ShieldAlert, CheckCircle2, Clock, HelpCircle } from 'lucide-react';
import { EvaluationResponse } from '../types';
import { fetchEvaluationResults } from '../services/api';

export const EvaluationView: React.FC = () => {
  const [data, setData] = useState<EvaluationResponse | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchEvaluationResults()
      .then(res => setData(res))
      .catch(err => console.error('Error fetching evaluation:', err))
      .finally(() => setLoading(false));
  }, []);

  const metrics = data?.ragas_metrics || {};
  const hasRagasMetrics = Object.keys(metrics).length > 0;

  return (
    <div className="page-container">
      <div className="page-header">
        <h1 className="page-title">RAGAS Benchmark Evaluation</h1>
        <p className="page-description">
          Automated benchmark testing evaluating Faithfulness, Answer Relevancy, Context Precision, and Context Recall.
        </p>
      </div>

      {!data?.llm_configured && (
        <div style={{
          backgroundColor: 'rgba(245, 158, 11, 0.1)',
          border: '1px solid rgba(245, 158, 11, 0.3)',
          borderRadius: '10px',
          padding: '1rem 1.25rem',
          marginBottom: '1.5rem',
          display: 'flex',
          alignItems: 'center',
          gap: '0.75rem',
          color: '#f59e0b'
        }}>
          <ShieldAlert size={20} />
          <div>
            <div style={{ fontWeight: 600, fontSize: '0.9rem' }}>Configure an LLM provider to run RAGAS evaluation.</div>
            <div style={{ fontSize: '0.8rem', opacity: 0.9 }}>
              Set OPENAI_API_KEY in your environment to generate valid LLM responses for automated RAGAS scoring.
            </div>
          </div>
        </div>
      )}

      {/* RAGAS Metric Cards */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '1rem', marginBottom: '2rem' }}>
        {[
          { name: 'Faithfulness', key: 'faithfulness', desc: 'Factual accuracy against retrieved context' },
          { name: 'Answer Relevancy', key: 'answer_relevancy', desc: 'Directness and completeness of answer' },
          { name: 'Context Precision', key: 'context_precision', desc: 'Signal-to-noise ratio in retrieved context' },
          { name: 'Context Recall', key: 'context_recall', desc: 'Coverage of ground truth information' }
        ].map(m => {
          const score = metrics[m.key];
          const isAvailable = score !== undefined && score !== null;

          return (
            <div key={m.key} style={{
              backgroundColor: 'var(--bg-surface)',
              border: '1px solid var(--border-subtle)',
              borderRadius: '10px',
              padding: '1.25rem'
            }}>
              <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: '0.25rem' }}>{m.name}</div>
              <div style={{ fontSize: '1.75rem', fontWeight: 700, color: isAvailable ? 'var(--accent-emerald)' : 'var(--text-muted)' }}>
                {isAvailable ? `${(score * 100).toFixed(1)}%` : 'Unavailable'}
              </div>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '0.5rem' }}>
                {m.desc}
              </div>
            </div>
          );
        })}
      </div>

      {/* Test Execution Summary */}
      <div style={{
        backgroundColor: 'var(--bg-surface)',
        border: '1px solid var(--border-subtle)',
        borderRadius: '12px',
        padding: '1.5rem',
        marginBottom: '2rem'
      }}>
        <h3 style={{ fontSize: '1.05rem', fontWeight: 600, color: 'var(--text-primary)', marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <BarChart2 size={18} color="var(--accent-primary)" />
          Benchmark Test Runs ({data?.test_cases_count || 0} Test Cases)
        </h3>

        {data?.sample_evaluations && data.sample_evaluations.length > 0 ? (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            {data.sample_evaluations.map((sample, idx) => (
              <div key={idx} style={{
                backgroundColor: 'var(--bg-app)',
                border: '1px solid var(--border-subtle)',
                borderRadius: '8px',
                padding: '1rem',
                fontSize: '0.85rem'
              }}>
                <div style={{ fontWeight: 600, color: 'var(--text-primary)', marginBottom: '0.35rem' }}>
                  Test #{idx + 1}: {sample.question}
                </div>
                <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>
                  <span style={{ fontWeight: 600 }}>Ground Truth:</span> {sample.ground_truth}
                </div>
                <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>
                  <span style={{ fontWeight: 600 }}>Generated Answer:</span> {sample.answer}
                </div>
                <div style={{ display: 'flex', gap: '1rem', fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                  <span>Contexts Retrieved: {sample.contexts?.length || 0}</span>
                  <span>Latency: {sample.latency_ms} ms</span>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div style={{ fontSize: '0.85rem', color: 'var(--text-muted)', fontStyle: 'italic', textAlign: 'center', padding: '1rem' }}>
            No evaluation benchmark results generated yet. Run <code style={{ color: 'var(--accent-primary)' }}>python evaluation/evaluate_ragas.py</code> to execute tests.
          </div>
        )}
      </div>
    </div>
  );
};

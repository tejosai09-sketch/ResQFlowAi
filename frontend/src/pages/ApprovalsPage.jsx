import { useCallback, useEffect, useState } from 'react';
import { Check, ClipboardCheck, RefreshCw, X } from 'lucide-react';
import { api } from '../services/api';
import { useOperations } from '../context/OperationsContext';
import StatusBadge from '../components/common/StatusBadge';
import { EmptyState, ErrorState, LoadingState } from '../components/common/StateFeedback';

export default function ApprovalsPage({ user }) {
  const { refreshAll } = useOperations();
  const [approvals, setApprovals] = useState([]);
  const [decisions, setDecisions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [busyId, setBusyId] = useState('');
  const [notes, setNotes] = useState({});
  const canReview = ['ADMIN', 'COMMANDER'].includes(user?.role);

  const load = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const [approvalResult, decisionResult] = await Promise.all([
        api.getApprovals('PENDING'),
        api.getDecisions(),
      ]);
      setApprovals(approvalResult.items || []);
      setDecisions(decisionResult.items || []);
    } catch (err) {
      setError(err.message || 'Unable to load approval requests');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { load(); }, [load]);

  const review = async (approval, approve) => {
    if (busyId) return;
    setBusyId(approval.id);
    setError('');
    try {
      if (approve) await api.approveRequest(approval.id, notes[approval.id] || '');
      else await api.rejectRequest(approval.id, notes[approval.id] || '');
      setNotes((current) => ({ ...current, [approval.id]: '' }));
      await Promise.all([load(), refreshAll(true)]);
    } catch (err) {
      setError(err.message || 'Unable to record the approval decision');
    } finally {
      setBusyId('');
    }
  };

  const decisionsById = Object.fromEntries(decisions.map((decision) => [decision.id, decision]));
  return (
    <section className="space-y-5" aria-labelledby="approvals-title">
      <header className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h1 id="approvals-title" className="flex items-center gap-2 text-lg font-bold text-white">
            <ClipboardCheck className="h-5 w-5 text-cyan-400" /> Human Approval Queue
          </h1>
          <p className="mt-1 text-xs text-slate-400">Review agent recommendations before any dispatch or resource reservation.</p>
        </div>
        <button type="button" onClick={load} disabled={loading} className="inline-flex items-center gap-2 rounded-lg border border-slate-700 px-3 py-2 text-xs text-slate-200 hover:border-cyan-500 focus:outline-none focus:ring-2 focus:ring-cyan-500 disabled:opacity-60">
          <RefreshCw className="h-3.5 w-3.5" /> Refresh queue
        </button>
      </header>

      {error && <ErrorState message={error} onRetry={load} />}
      {loading ? <LoadingState /> : approvals.length === 0 ? <EmptyState title="No pending approval requests" /> : (
        <div className="space-y-3">
          {approvals.map((approval) => {
            const decision = decisionsById[approval.decision_id];
            return (
              <article key={approval.id} className="rounded-xl border border-slate-800 bg-[#0b1322] p-4 space-y-3" aria-labelledby={`approval-${approval.id}`}>
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div>
                    <h2 id={`approval-${approval.id}`} className="text-sm font-semibold text-white">{approval.title}</h2>
                    <p className="mt-1 text-xs text-slate-400">Request {approval.id} · Decision {approval.decision_id}</p>
                  </div>
                  <StatusBadge status={approval.status} />
                </div>
                {decision && <div className="rounded-lg border border-slate-800 bg-slate-950/60 p-3 text-xs text-slate-300 space-y-1">
                  <p>{decision.summary}</p>
                  <p className="text-cyan-200">Recommended action: {decision.recommended_action}</p>
                </div>}
                <label className="block space-y-1 text-xs text-slate-300" htmlFor={`review-note-${approval.id}`}>
                  Review note <span className="text-slate-500">(optional)</span>
                  <textarea id={`review-note-${approval.id}`} value={notes[approval.id] || ''} onChange={(event) => setNotes((current) => ({ ...current, [approval.id]: event.target.value }))} rows={2} maxLength={500} disabled={!canReview || Boolean(busyId)} className="w-full resize-y rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white focus:outline-none focus:ring-2 focus:ring-cyan-500 disabled:opacity-60" placeholder="Record the operational rationale" />
                </label>
                {canReview ? <div className="flex gap-2">
                  <button type="button" onClick={() => review(approval, true)} disabled={Boolean(busyId)} className="inline-flex items-center gap-1.5 rounded-lg bg-emerald-700 px-3 py-2 text-xs font-semibold text-white hover:bg-emerald-600 focus:outline-none focus:ring-2 focus:ring-emerald-400 disabled:opacity-50"><Check className="h-3.5 w-3.5" /> Approve</button>
                  <button type="button" onClick={() => review(approval, false)} disabled={Boolean(busyId)} className="inline-flex items-center gap-1.5 rounded-lg border border-rose-500/50 px-3 py-2 text-xs font-semibold text-rose-200 hover:bg-rose-500/10 focus:outline-none focus:ring-2 focus:ring-rose-400 disabled:opacity-50"><X className="h-3.5 w-3.5" /> Reject</button>
                </div> : <p className="text-xs text-amber-200" role="status">Only a commander or administrator can review this request.</p>}
              </article>
            );
          })}
        </div>
      )}
    </section>
  );
}

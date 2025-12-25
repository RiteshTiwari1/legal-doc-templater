'use client';

import { useState, useEffect } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { getDraftDetail, InstanceDetail } from '@/lib/api';
import Link from 'next/link';

export default function DraftDetailPage() {
  const params = useParams();
  const router = useRouter();
  const draftId = parseInt(params.id as string);
  
  const [draft, setDraft] = useState<InstanceDetail | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (draftId) {
      loadDraft();
    }
  }, [draftId]);

  const loadDraft = async () => {
    setLoading(true);
    try {
      const data = await getDraftDetail(draftId);
      setDraft(data);
    } catch (error) {
      console.error('Error loading draft:', error);
      alert('Error loading draft. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleDownload = () => {
    if (!draft) return;
    const blob = new Blob([draft.draft_md], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `draft-${draft.id}.md`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  const handleCopy = () => {
    if (!draft) return;
    navigator.clipboard.writeText(draft.draft_md);
    alert('Draft copied to clipboard!');
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
          <p className="mt-4 text-gray-600">Loading draft...</p>
        </div>
      </div>
    );
  }

  if (!draft) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <p className="text-gray-600 mb-4">Draft not found.</p>
          <Link href="/drafts" className="text-blue-600 hover:text-blue-700">
            ← Back to Drafts
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">{draft.template_title}</h1>
              <p className="text-sm text-gray-600">Draft #{draft.id}</p>
            </div>
            <Link
              href="/drafts"
              className="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-lg hover:bg-gray-50"
            >
              ← Back to Drafts
            </Link>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Draft Info */}
          <div className="lg:col-span-1">
            <div className="bg-white rounded-lg shadow-sm p-6 mb-6">
              <h2 className="text-lg font-semibold text-gray-900 mb-4">Draft Information</h2>
              <div className="space-y-4">
                <div>
                  <label className="text-sm font-medium text-gray-700">Template</label>
                  <p className="text-gray-900">{draft.template_title}</p>
                </div>
                <div>
                  <label className="text-sm font-medium text-gray-700">User Query</label>
                  <p className="text-gray-900">"{draft.user_query}"</p>
                </div>
                <div>
                  <label className="text-sm font-medium text-gray-700">Status</label>
                  <p className="text-gray-900">
                    <span className="px-2 py-1 text-xs font-medium bg-green-100 text-green-800 rounded">
                      {draft.status}
                    </span>
                  </p>
                </div>
                <div>
                  <label className="text-sm font-medium text-gray-700">Created</label>
                  <p className="text-gray-900">
                    {new Date(draft.created_at).toLocaleString()}
                  </p>
                </div>
              </div>
            </div>

            {/* Answers Used */}
            {draft.answers_json && Object.keys(draft.answers_json).length > 0 && (
              <div className="bg-white rounded-lg shadow-sm p-6">
                <h2 className="text-lg font-semibold text-gray-900 mb-4">Variables Used</h2>
                <div className="space-y-2">
                  {Object.entries(draft.answers_json).map(([key, value]) => (
                    <div key={key} className="border-l-4 border-blue-500 pl-3 py-1">
                      <p className="text-sm font-medium text-gray-900">{key}</p>
                      <p className="text-sm text-gray-600">{String(value)}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Draft Content */}
          <div className="lg:col-span-2">
            <div className="bg-white rounded-lg shadow-sm p-6">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-lg font-semibold text-gray-900">Draft Content</h2>
                <div className="flex gap-2">
                  <button
                    onClick={handleCopy}
                    className="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-lg hover:bg-gray-50"
                  >
                    Copy
                  </button>
                  <button
                    onClick={handleDownload}
                    className="px-4 py-2 text-sm font-medium text-white bg-blue-600 rounded-lg hover:bg-blue-700"
                  >
                    Download .md
                  </button>
                </div>
              </div>
              <div className="bg-gray-50 rounded-lg p-4 max-h-[600px] overflow-y-auto">
                <pre className="text-sm text-gray-800 whitespace-pre-wrap font-mono">
                  {draft.draft_md}
                </pre>
              </div>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}


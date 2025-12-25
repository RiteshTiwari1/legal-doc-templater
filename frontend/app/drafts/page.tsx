'use client';

import { useState, useEffect } from 'react';
import { getDraftHistory, InstanceListItem } from '@/lib/api';
import Link from 'next/link';

export default function DraftsPage() {
  const [drafts, setDrafts] = useState<InstanceListItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDrafts();
  }, []);

  const loadDrafts = async () => {
    setLoading(true);
    try {
      const data = await getDraftHistory();
      setDrafts(data);
    } catch (error) {
      console.error('Error loading drafts:', error);
      alert('Error loading drafts. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">Draft History</h1>
              <p className="text-sm text-gray-600">View all generated documents</p>
            </div>
            <Link
              href="/"
              className="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-lg hover:bg-gray-50"
            >
              ← Back to Home
            </Link>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-8">
        {loading ? (
          <div className="text-center py-12">
            <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
            <p className="mt-4 text-gray-600">Loading drafts...</p>
          </div>
        ) : drafts.length === 0 ? (
          <div className="bg-white rounded-lg shadow-sm p-12 text-center">
            <p className="text-gray-600 mb-4">No drafts found.</p>
            <Link
              href="/"
              className="text-blue-600 hover:text-blue-700 font-medium"
            >
              Create your first draft →
            </Link>
          </div>
        ) : (
          <div className="space-y-4">
            {drafts.map((draft) => (
              <Link
                key={draft.id}
                href={`/drafts/${draft.id}`}
                className="block bg-white rounded-lg shadow-sm p-6 hover:shadow-md transition-shadow"
              >
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <h3 className="text-lg font-semibold text-gray-900 mb-2">
                      {draft.template_title}
                    </h3>
                    <p className="text-sm text-gray-600 mb-2">
                      Query: "{draft.user_query}"
                    </p>
                    <p className="text-sm text-gray-500 line-clamp-2">
                      {draft.preview}
                    </p>
                    <p className="text-xs text-gray-400 mt-2">
                      Created: {new Date(draft.created_at).toLocaleString()}
                    </p>
                  </div>
                  <div className="ml-4">
                    <span className="px-3 py-1 text-sm font-medium bg-blue-100 text-blue-800 rounded">
                      View →
                    </span>
                  </div>
                </div>
              </Link>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}


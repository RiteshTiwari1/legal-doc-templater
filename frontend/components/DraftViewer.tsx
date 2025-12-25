'use client';

import { useState } from 'react';
import { marked } from 'marked';

interface DraftViewerProps {
  draft: string;
  instanceId: number | null;
  onReset: () => void;
}

export default function DraftViewer({ draft, instanceId, onReset }: DraftViewerProps) {
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(draft);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleDownloadMarkdown = () => {
    const blob = new Blob([draft], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `draft_${instanceId || 'new'}.md`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  // Convert markdown to HTML for preview
  const htmlContent = marked(draft);

  return (
    <div className="bg-white rounded-lg shadow-sm p-6 mb-6">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-lg font-semibold">Generated Draft</h2>
        <div className="flex gap-2">
          <button
            onClick={handleCopy}
            className="px-4 py-2 text-sm border border-gray-300 rounded-lg hover:bg-gray-50"
          >
            {copied ? 'Copied!' : 'Copy'}
          </button>
          <button
            onClick={handleDownloadMarkdown}
            className="px-4 py-2 text-sm border border-gray-300 rounded-lg hover:bg-gray-50"
          >
            Download .md
          </button>
          <button
            onClick={onReset}
            className="px-4 py-2 text-sm bg-blue-600 text-white rounded-lg hover:bg-blue-700"
          >
            New Draft
          </button>
        </div>
      </div>

      {/* Markdown Preview */}
      <div className="border border-gray-200 rounded-lg p-6 bg-gray-50">
        <div
          className="prose max-w-none"
          dangerouslySetInnerHTML={{ __html: htmlContent }}
        />
      </div>

      {/* Raw Markdown (collapsible) */}
      <details className="mt-4">
        <summary className="cursor-pointer text-sm text-gray-600 hover:text-gray-800">
          View Raw Markdown
        </summary>
        <pre className="mt-2 p-4 bg-gray-100 rounded-lg overflow-x-auto text-sm">
          {draft}
        </pre>
      </details>
    </div>
  );
}


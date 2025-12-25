'use client';

import { useState } from 'react';
import { WebSearchResult } from '@/lib/api';
import { processWebDocument } from '@/lib/api';

interface WebSearchResultsProps {
  results: WebSearchResult[];
  userQuery: string;
  onTemplateCreated: (templateId: string) => void;
  onError: (error: string) => void;
}

export default function WebSearchResults({ results, userQuery, onTemplateCreated, onError }: WebSearchResultsProps) {
  const [processing, setProcessing] = useState<string | null>(null);

  const handleProcessDocument = async (url: string) => {
    setProcessing(url);
    try {
      const result = await processWebDocument(url, userQuery);
      if (result.template_id) {
        onTemplateCreated(result.template_id);
      } else {
        onError('Failed to create template from web document');
      }
    } catch (error: any) {
      console.error('Error processing web document:', error);
      onError(error?.response?.data?.detail || 'Failed to process web document. Please try again.');
    } finally {
      setProcessing(null);
    }
  };

  if (results.length === 0) {
    return null;
  }

  return (
    <div className="bg-white rounded-lg shadow-sm p-6 mb-6">
      <div className="mb-4">
        <h3 className="text-lg font-semibold text-gray-900 mb-2">
          🌐 Found Similar Documents Online
        </h3>
        <p className="text-sm text-gray-600">
          No templates found in your library, but we found similar documents on the web. 
          Click "Create Template" to automatically process and add them to your library.
        </p>
      </div>

      <div className="space-y-4">
        {results.map((result, index) => (
          <div
            key={index}
            className="border border-gray-200 rounded-lg p-4 hover:border-blue-300 transition-colors"
          >
            <div className="flex items-start justify-between">
              <div className="flex-1">
                <h4 className="font-medium text-gray-900 mb-1">{result.title || 'Untitled Document'}</h4>
                <p className="text-sm text-gray-600 mb-2 line-clamp-2">{result.snippet}</p>
                <a
                  href={result.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-xs text-blue-600 hover:text-blue-700 break-all"
                >
                  {result.url}
                </a>
                {result.score > 0 && (
                  <p className="text-xs text-gray-500 mt-1">
                    Relevance: {(result.score * 100).toFixed(0)}%
                  </p>
                )}
              </div>
              <div className="ml-4">
                <button
                  onClick={() => handleProcessDocument(result.url)}
                  disabled={processing === result.url}
                  className="px-4 py-2 text-sm font-medium text-white bg-blue-600 rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {processing === result.url ? (
                    <span className="flex items-center gap-2">
                      <span className="inline-block w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></span>
                      Processing...
                    </span>
                  ) : (
                    'Create Template'
                  )}
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className="mt-4 p-3 bg-blue-50 rounded-lg">
        <p className="text-xs text-blue-800">
          💡 <strong>Note:</strong> Processing may take 30-60 seconds. The system will download the document, 
          extract variables, and create a template automatically.
        </p>
      </div>
    </div>
  );
}


'use client';

import { useState, useEffect } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { getTemplate, TemplateResponse } from '@/lib/api';
import Link from 'next/link';

export default function TemplateDetailPage() {
  const params = useParams();
  const router = useRouter();
  const templateId = params.id as string;
  
  const [template, setTemplate] = useState<TemplateResponse | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (templateId) {
      loadTemplate();
    }
  }, [templateId]);

  const loadTemplate = async () => {
    setLoading(true);
    try {
      const data = await getTemplate(templateId);
      setTemplate(data);
    } catch (error) {
      console.error('Error loading template:', error);
      alert('Error loading template. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
          <p className="mt-4 text-gray-600">Loading template...</p>
        </div>
      </div>
    );
  }

  if (!template) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <p className="text-gray-600 mb-4">Template not found.</p>
          <Link href="/templates" className="text-blue-600 hover:text-blue-700">
            ← Back to Templates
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
              <h1 className="text-2xl font-bold text-gray-900">{template.title}</h1>
              <p className="text-sm text-gray-600">Template Details</p>
            </div>
            <Link
              href="/templates"
              className="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-lg hover:bg-gray-50"
            >
              ← Back to Templates
            </Link>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Template Info */}
          <div className="lg:col-span-1">
            <div className="bg-white rounded-lg shadow-sm p-6">
              <h2 className="text-lg font-semibold text-gray-900 mb-4">Template Information</h2>
              <div className="space-y-4">
                <div>
                  <label className="text-sm font-medium text-gray-700">Document Type</label>
                  <p className="text-gray-900">{template.doc_type || 'Not specified'}</p>
                </div>
                <div>
                  <label className="text-sm font-medium text-gray-700">Jurisdiction</label>
                  <p className="text-gray-900">{template.jurisdiction || 'Not specified'}</p>
                </div>
                <div>
                  <label className="text-sm font-medium text-gray-700">Variables</label>
                  <p className="text-gray-900">{template.variables.length} variables</p>
                </div>
                {template.similarity_tags && template.similarity_tags.length > 0 && (
                  <div>
                    <label className="text-sm font-medium text-gray-700">Tags</label>
                    <div className="flex flex-wrap gap-2 mt-1">
                      {template.similarity_tags.map((tag, idx) => (
                        <span key={idx} className="px-2 py-1 text-xs font-medium bg-blue-100 text-blue-800 rounded">
                          {tag}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
                <div>
                  <label className="text-sm font-medium text-gray-700">Created</label>
                  <p className="text-gray-900">
                    {new Date(template.created_at).toLocaleString()}
                  </p>
                </div>
                {template.file_description && (
                  <div>
                    <label className="text-sm font-medium text-gray-700">Description</label>
                    <p className="text-gray-900">{template.file_description}</p>
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* Variables and Template Body */}
          <div className="lg:col-span-2 space-y-6">
            {/* Variables */}
            <div className="bg-white rounded-lg shadow-sm p-6">
              <h2 className="text-lg font-semibold text-gray-900 mb-4">
                Variables ({template.variables.length})
              </h2>
              <div className="space-y-4">
                {template.variables.map((variable) => (
                  <div key={variable.key} className="border-l-4 border-blue-500 pl-4 py-2">
                    <div className="flex items-center justify-between mb-1">
                      <h3 className="font-medium text-gray-900">{variable.label}</h3>
                      <div className="flex gap-2">
                        {variable.required && (
                          <span className="px-2 py-1 text-xs font-medium bg-red-100 text-red-800 rounded">
                            Required
                          </span>
                        )}
                        {variable.dtype && (
                          <span className="px-2 py-1 text-xs font-medium bg-gray-100 text-gray-800 rounded">
                            {variable.dtype}
                          </span>
                        )}
                      </div>
                    </div>
                    <p className="text-sm text-gray-600 mb-1">
                      <code className="text-xs bg-gray-100 px-1 rounded">{variable.key}</code>
                    </p>
                    {variable.description && (
                      <p className="text-sm text-gray-700 mb-1">{variable.description}</p>
                    )}
                    {variable.example && (
                      <p className="text-xs text-gray-500">
                        Example: <span className="font-mono">{variable.example}</span>
                      </p>
                    )}
                  </div>
                ))}
              </div>
            </div>

            {/* Template Body Preview */}
            <div className="bg-white rounded-lg shadow-sm p-6">
              <h2 className="text-lg font-semibold text-gray-900 mb-4">Template Preview</h2>
              <div className="bg-gray-50 rounded-lg p-4 max-h-96 overflow-y-auto">
                <pre className="text-sm text-gray-800 whitespace-pre-wrap font-mono">
                  {template.body_md}
                </pre>
              </div>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}


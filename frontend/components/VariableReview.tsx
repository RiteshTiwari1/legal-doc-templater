'use client';

import { useState } from 'react';
import { UploadResponse, VariableDefinition } from '@/lib/api';

interface VariableReviewProps {
  uploadResult: UploadResponse;
  onSave: (data: {
    title: string;
    file_description?: string;
    jurisdiction?: string;
    doc_type?: string;
    variables: VariableDefinition[];
    similarity_tags: string[];
  }) => void;
  onDiscard: () => void;
  saving: boolean;
  saved: boolean;
}

export default function VariableReview({
  uploadResult,
  onSave,
  onDiscard,
  saving,
  saved,
}: VariableReviewProps) {
  const [title, setTitle] = useState('');
  const [fileDescription, setFileDescription] = useState('');
  const [jurisdiction, setJurisdiction] = useState('');
  const [docType, setDocType] = useState('');
  const [variables, setVariables] = useState(uploadResult.detected_variables);
  const [tags, setTags] = useState(uploadResult.similarity_tags);

  const handleSave = () => {
    if (!title.trim()) {
      alert('Please enter a template title');
      return;
    }

    onSave({
      title,
      file_description: fileDescription || undefined,
      jurisdiction: jurisdiction || undefined,
      doc_type: docType || undefined,
      variables,
      similarity_tags: tags,
    });
  };

  const toggleVariable = (index: number) => {
    const newVars = [...variables];
    newVars[index] = { ...newVars[index], required: !newVars[index].required };
    setVariables(newVars);
  };

  const removeVariable = (index: number) => {
    setVariables(variables.filter((_, i) => i !== index));
  };

  return (
    <div className="bg-white rounded-lg shadow-sm p-6">
      <h2 className="text-xl font-semibold mb-4">Review Detected Variables</h2>

      {/* Template Metadata */}
      <div className="mb-6 space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Template Title *
          </label>
          <input
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="e.g., Incident Notice to Insurer"
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Document Type
            </label>
            <input
              type="text"
              value={docType}
              onChange={(e) => setDocType(e.target.value)}
              placeholder="e.g., legal_notice"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Jurisdiction
            </label>
            <input
              type="text"
              value={jurisdiction}
              onChange={(e) => setJurisdiction(e.target.value)}
              placeholder="e.g., IN"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Description
          </label>
          <textarea
            value={fileDescription}
            onChange={(e) => setFileDescription(e.target.value)}
            placeholder="Description of the template..."
            rows={2}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
      </div>

      {/* Variables List */}
      <div className="mb-6">
        <h3 className="text-lg font-medium mb-3">Variables ({variables.length})</h3>
        <div className="space-y-3">
          {variables.map((var_, index) => (
            <div
              key={index}
              className="border border-gray-200 rounded-lg p-4 flex items-start justify-between"
            >
              <div className="flex-1">
                <div className="flex items-center gap-2 mb-1">
                  <span className="font-medium">{var_.label}</span>
                  <span className="text-xs text-gray-500">({var_.key})</span>
                  {var_.required && (
                    <span className="text-xs bg-red-100 text-red-800 px-2 py-0.5 rounded">
                      Required
                    </span>
                  )}
                </div>
                {var_.description && (
                  <p className="text-sm text-gray-600 mb-1">{var_.description}</p>
                )}
                {var_.example && (
                  <p className="text-xs text-gray-500">Example: {var_.example}</p>
                )}
              </div>
              <div className="flex gap-2">
                <button
                  onClick={() => toggleVariable(index)}
                  className="text-sm text-blue-600 hover:text-blue-800"
                >
                  {var_.required ? 'Make Optional' : 'Make Required'}
                </button>
                <button
                  onClick={() => removeVariable(index)}
                  className="text-sm text-red-600 hover:text-red-800"
                >
                  Remove
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Tags */}
      <div className="mb-6">
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Similarity Tags
        </label>
        <div className="flex flex-wrap gap-2">
          {tags.map((tag, index) => (
            <span
              key={index}
              className="px-3 py-1 bg-blue-100 text-blue-800 rounded-full text-sm"
            >
              {tag}
            </span>
          ))}
        </div>
      </div>

      {/* Actions */}
      <div className="flex justify-end gap-4">
        <button
          onClick={onDiscard}
          className="px-6 py-2 border border-gray-300 rounded-lg hover:bg-gray-50"
        >
          Discard
        </button>
        <button
          onClick={handleSave}
          disabled={saving || saved || !title.trim()}
          className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50"
        >
          {saving ? 'Saving...' : saved ? 'Saved!' : 'Save Template'}
        </button>
      </div>
    </div>
  );
}


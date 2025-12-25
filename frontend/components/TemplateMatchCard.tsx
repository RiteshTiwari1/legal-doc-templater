'use client';

import { TemplateMatch } from '@/lib/api';
import { useState } from 'react';

interface TemplateMatchCardProps {
  matches: TemplateMatch[];
  alternatives: TemplateMatch[];
  onSelect: (templateId: string) => void;
}

export default function TemplateMatchCard({
  matches,
  alternatives,
  onSelect,
}: TemplateMatchCardProps) {
  const [showAlternatives, setShowAlternatives] = useState(false);

  const topMatch = matches[0];

  return (
    <div className="bg-white rounded-lg shadow-sm p-6 mb-6">
      <h2 className="text-lg font-semibold mb-4">Template Matches</h2>

      {/* Top Match */}
      {topMatch && (
        <div className="border-2 border-blue-200 rounded-lg p-4 mb-4 bg-blue-50">
          <div className="flex items-start justify-between mb-2">
            <div>
              <h3 className="font-semibold text-lg">{topMatch.title}</h3>
              <p className="text-sm text-gray-600 mt-1">{topMatch.justification}</p>
            </div>
            <div className="text-right">
              <div className="text-2xl font-bold text-blue-600">
                {(topMatch.score * 100).toFixed(0)}%
              </div>
              <div className="text-xs text-gray-500">Match</div>
            </div>
          </div>
          
          <div className="mt-4">
            <button
              onClick={() => onSelect(topMatch.template_id)}
              className="w-full px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
            >
              Use This Template
            </button>
          </div>
        </div>
      )}

      {/* Alternatives */}
      {alternatives.length > 0 && (
        <div>
          <button
            onClick={() => setShowAlternatives(!showAlternatives)}
            className="text-sm text-blue-600 hover:text-blue-800 mb-2"
          >
            {showAlternatives ? 'Hide' : 'Show'} Alternatives ({alternatives.length})
          </button>

          {showAlternatives && (
            <div className="space-y-3 mt-3">
              {alternatives.map((alt) => (
                <div
                  key={alt.template_id}
                  className="border border-gray-200 rounded-lg p-4 hover:bg-gray-50"
                >
                  <div className="flex items-start justify-between mb-2">
                    <div>
                      <h4 className="font-medium">{alt.title}</h4>
                      <p className="text-sm text-gray-600 mt-1">{alt.justification}</p>
                    </div>
                    <div className="text-right">
                      <div className="text-lg font-semibold text-gray-600">
                        {(alt.score * 100).toFixed(0)}%
                      </div>
                    </div>
                  </div>
                  <button
                    onClick={() => onSelect(alt.template_id)}
                    className="mt-2 text-sm text-blue-600 hover:text-blue-800"
                  >
                    Use This Template →
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {!topMatch && alternatives.length === 0 && (
        <p className="text-gray-500 text-center py-8">
          No matching templates found. Try uploading a template first.
        </p>
      )}
    </div>
  );
}


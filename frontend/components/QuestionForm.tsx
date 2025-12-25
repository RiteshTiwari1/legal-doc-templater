'use client';

import { useState } from 'react';
import { QuestionItem } from '@/lib/api';

interface QuestionFormProps {
  questions: QuestionItem[];
  prefilled: Record<string, any>;
  onSubmit: (answers: Record<string, any>) => void;
  onCancel: () => void;
}

export default function QuestionForm({
  questions,
  prefilled,
  onSubmit,
  onCancel,
}: QuestionFormProps) {
  const [answers, setAnswers] = useState<Record<string, any>>({});

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSubmit(answers);
  };

  const handleChange = (key: string, value: any) => {
    setAnswers({ ...answers, [key]: value });
  };

  return (
    <div className="bg-white rounded-lg shadow-sm p-6 mb-6">
      <h2 className="text-lg font-semibold mb-4">Fill in the Details</h2>

      {/* Pre-filled values */}
      {Object.keys(prefilled).length > 0 && (
        <div className="mb-6 p-4 bg-green-50 border border-green-200 rounded-lg">
          <h3 className="font-medium text-green-800 mb-2">Pre-filled Values:</h3>
          <div className="space-y-1">
            {Object.entries(prefilled).map(([key, value]) => (
              <div key={key} className="text-sm">
                <span className="font-medium">{key}:</span> {String(value)}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Questions Form */}
      <form onSubmit={handleSubmit} className="space-y-4">
        {questions.map((question) => (
          <div key={question.variable_key} className="border border-gray-200 rounded-lg p-4">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              {question.question}
              {question.required && <span className="text-red-500 ml-1">*</span>}
            </label>
            <input
              type="text"
              value={answers[question.variable_key] || ''}
              onChange={(e) => handleChange(question.variable_key, e.target.value)}
              placeholder={question.example ? `Example: ${question.example}` : ''}
              required={question.required}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
            {question.example && (
              <p className="text-xs text-gray-500 mt-1">Example: {question.example}</p>
            )}
          </div>
        ))}

        <div className="flex justify-end gap-4 pt-4">
          <button
            type="button"
            onClick={onCancel}
            className="px-6 py-2 border border-gray-300 rounded-lg hover:bg-gray-50"
          >
            Cancel
          </button>
          <button
            type="submit"
            className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
          >
            Generate Draft
          </button>
        </div>
      </form>
    </div>
  );
}


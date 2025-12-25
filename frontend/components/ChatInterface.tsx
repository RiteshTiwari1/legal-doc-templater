'use client';

import { useState } from 'react';
import { matchTemplates, getQuestions, generateDraft, TemplateMatch, QuestionItem, WebSearchResult } from '@/lib/api';
import TemplateMatchCard from './TemplateMatchCard';
import QuestionForm from './QuestionForm';
import DraftViewer from './DraftViewer';
import WebSearchResults from './WebSearchResults';

export default function ChatInterface() {
  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [matches, setMatches] = useState<TemplateMatch[]>([]);
  const [alternatives, setAlternatives] = useState<TemplateMatch[]>([]);
  const [webResults, setWebResults] = useState<WebSearchResult[]>([]);
  const [selectedTemplate, setSelectedTemplate] = useState<string | null>(null);
  const [questions, setQuestions] = useState<QuestionItem[]>([]);
  const [prefilled, setPrefilled] = useState<Record<string, any>>({});
  const [draft, setDraft] = useState<string | null>(null);
  const [instanceId, setInstanceId] = useState<number | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;

    setLoading(true);
    try {
      const response = await matchTemplates(query);
      setMatches(response.matches);
      setAlternatives(response.alternatives);
      setWebResults(response.web_results || []);
      setSelectedTemplate(null);
      setQuestions([]);
      setDraft(null);
    } catch (error) {
      console.error('Error matching templates:', error);
      alert('Error finding templates. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleSelectTemplate = async (templateId: string) => {
    setSelectedTemplate(templateId);
    setLoading(true);
    try {
      const response = await getQuestions(templateId, query);
      setQuestions(response.questions);
      setPrefilled(response.prefilled);
    } catch (error) {
      console.error('Error getting questions:', error);
      alert('Error loading questions. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleAnswerQuestions = async (answers: Record<string, any>) => {
    if (!selectedTemplate) return;

    setLoading(true);
    try {
      // Merge prefilled and answers
      const allAnswers = { ...prefilled, ...answers };
      
      const response = await generateDraft(selectedTemplate, query, allAnswers);
      setDraft(response.draft_md);
      setInstanceId(response.instance_id);
    } catch (error) {
      console.error('Error generating draft:', error);
      alert('Error generating draft. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setQuery('');
    setMatches([]);
    setAlternatives([]);
    setWebResults([]);
    setSelectedTemplate(null);
    setQuestions([]);
    setPrefilled({});
    setDraft(null);
    setInstanceId(null);
  };

  const handleWebTemplateCreated = async (templateId: string) => {
    // Template created from web document, now get questions for it
    setSelectedTemplate(templateId);
    setWebResults([]); // Clear web results
    setLoading(true);
    try {
      const response = await getQuestions(templateId, query);
      setQuestions(response.questions);
      setPrefilled(response.prefilled);
    } catch (error) {
      console.error('Error getting questions:', error);
      alert('Template created! But error loading questions. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto">
      {/* Chat Input */}
      <div className="bg-white rounded-lg shadow-sm p-6 mb-6">
        <form onSubmit={handleSubmit} className="flex gap-4">
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Draft a notice to insurer in India..."
            className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            disabled={loading}
          />
          <button
            type="submit"
            disabled={loading || !query.trim()}
            className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? 'Searching...' : 'Search'}
          </button>
        </form>
      </div>

      {/* Web Search Results (Bonus Feature) */}
      {webResults.length > 0 && !selectedTemplate && !draft && (
        <WebSearchResults
          results={webResults}
          userQuery={query}
          onTemplateCreated={handleWebTemplateCreated}
          onError={(error) => alert(error)}
        />
      )}

      {/* Template Matches */}
      {matches.length > 0 && !selectedTemplate && !draft && (
        <TemplateMatchCard
          matches={matches}
          alternatives={alternatives}
          onSelect={handleSelectTemplate}
        />
      )}

      {/* Questions Form */}
      {selectedTemplate && questions.length > 0 && !draft && (
        <QuestionForm
          questions={questions}
          prefilled={prefilled}
          onSubmit={handleAnswerQuestions}
          onCancel={handleReset}
        />
      )}

      {/* Draft Viewer */}
      {draft && (
        <DraftViewer
          draft={draft}
          instanceId={instanceId}
          onReset={handleReset}
        />
      )}

      {/* Empty State */}
      {!matches.length && !webResults.length && !selectedTemplate && !draft && !loading && (
        <div className="bg-white rounded-lg shadow-sm p-12 text-center">
          <p className="text-gray-500">Enter a query to find matching templates and draft documents.</p>
          <p className="text-sm text-gray-400 mt-2">Example: "Draft a notice to insurer in India"</p>
        </div>
      )}
    </div>
  );
}


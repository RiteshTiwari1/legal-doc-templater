'use client';

import { useState } from 'react';
import { uploadDocument, createTemplate, UploadResponse, VariableDefinition } from '@/lib/api';
import VariableReview from './VariableReview';

export default function UploadZone() {
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [uploadResult, setUploadResult] = useState<UploadResponse | null>(null);
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
      setUploadResult(null);
      setSaved(false);
    }
  };

  const handleUpload = async () => {
    if (!file) return;

    setUploading(true);
    try {
      console.log('Starting upload...', file.name);
      const result = await uploadDocument(file);
      console.log('Upload successful:', result);
      setUploadResult(result);
    } catch (error: any) {
      console.error('Error uploading file:', error);
      console.error('Error details:', {
        message: error?.message,
        response: error?.response?.data,
        status: error?.response?.status,
        code: error?.code,
      });
      
      let errorMessage = 'Unknown error';
      if (error?.code === 'ECONNABORTED' || error?.message?.includes('timeout')) {
        errorMessage = 'Request timed out. The file is being processed but it\'s taking longer than expected. Please try again in a moment.';
      } else if (error?.response?.data?.detail) {
        errorMessage = error.response.data.detail;
      } else if (error?.message) {
        errorMessage = error.message;
      }
      
      alert(`Error uploading file: ${errorMessage}. Please try again.`);
    } finally {
      setUploading(false);
    }
  };

  const handleSave = async (templateData: {
    title: string;
    file_description?: string;
    jurisdiction?: string;
    doc_type?: string;
    variables: VariableDefinition[];
    similarity_tags: string[];
  }) => {
    if (!uploadResult) return;

    setSaving(true);
    try {
      // Create template from upload result
      await createTemplate({
        title: templateData.title,
        file_description: templateData.file_description,
        jurisdiction: templateData.jurisdiction,
        doc_type: templateData.doc_type,
        body_md: uploadResult.preview_template.split('---\n')[2] || uploadResult.preview_template,
        variables: templateData.variables,
        similarity_tags: templateData.similarity_tags,
      });
      
      setSaved(true);
      alert('Template saved successfully!');
    } catch (error) {
      console.error('Error saving template:', error);
      alert('Error saving template. Please try again.');
    } finally {
      setSaving(false);
    }
  };

  const handleDiscard = () => {
    setFile(null);
    setUploadResult(null);
    setSaved(false);
  };

  return (
    <div className="max-w-4xl mx-auto">
      {!uploadResult ? (
        <div className="bg-white rounded-lg shadow-sm p-8">
          <h2 className="text-xl font-semibold mb-4">Upload Document</h2>
          
          <div className="border-2 border-dashed border-gray-300 rounded-lg p-12 text-center">
            <input
              type="file"
              accept=".docx,.pdf"
              onChange={handleFileChange}
              className="hidden"
              id="file-upload"
            />
            <label
              htmlFor="file-upload"
              className="cursor-pointer block"
            >
              <svg
                className="mx-auto h-12 w-12 text-gray-400"
                stroke="currentColor"
                fill="none"
                viewBox="0 0 48 48"
              >
                <path
                  d="M28 8H12a4 4 0 00-4 4v20m32-12v8m0 0v8a4 4 0 01-4 4H12a4 4 0 01-4-4v-4m32-4l-3.172-3.172a4 4 0 00-5.656 0L28 28M8 32l9.172-9.172a4 4 0 015.656 0L28 28m0 0l4 4m4-24h8m-4-4v8m-12 4h.02"
                  strokeWidth={2}
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
              </svg>
              <span className="mt-2 block text-sm font-medium text-gray-900">
                {file ? file.name : 'Click to upload DOCX or PDF'}
              </span>
              <span className="mt-1 block text-xs text-gray-500">
                Maximum file size: 10MB
              </span>
            </label>
          </div>

          {file && (
            <div className="mt-6 flex justify-end">
              <button
                onClick={handleUpload}
                disabled={uploading}
                className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50"
              >
                {uploading ? 'Processing...' : 'Process Document'}
              </button>
            </div>
          )}
        </div>
      ) : (
        <VariableReview
          uploadResult={uploadResult}
          onSave={handleSave}
          onDiscard={handleDiscard}
          saving={saving}
          saved={saved}
        />
      )}
    </div>
  );
}


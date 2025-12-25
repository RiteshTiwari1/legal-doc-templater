'use client';

import { useState } from 'react';
import Link from 'next/link';
import ChatInterface from '@/components/ChatInterface';
import UploadZone from '@/components/UploadZone';

export default function Home() {
  const [activeTab, setActiveTab] = useState<'chat' | 'upload'>('chat');

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">Legal Document Templater</h1>
              <p className="text-sm text-gray-600">Transform documents into reusable templates</p>
            </div>
            <nav className="flex gap-4">
              <Link
                href="/templates"
                className="px-4 py-2 text-sm font-medium text-gray-700 hover:text-gray-900"
              >
                Templates
              </Link>
              <Link
                href="/drafts"
                className="px-4 py-2 text-sm font-medium text-gray-700 hover:text-gray-900"
              >
                Draft History
              </Link>
            </nav>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-8">
        {/* Tabs */}
        <div className="mb-6 border-b border-gray-200">
          <nav className="flex space-x-8">
            <button
              onClick={() => setActiveTab('chat')}
              className={`py-4 px-1 border-b-2 font-medium text-sm ${
                activeTab === 'chat'
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              Draft Documents
            </button>
            <button
              onClick={() => setActiveTab('upload')}
              className={`py-4 px-1 border-b-2 font-medium text-sm ${
                activeTab === 'upload'
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              Upload Template
            </button>
          </nav>
        </div>

        {/* Content */}
        {activeTab === 'chat' ? <ChatInterface /> : <UploadZone />}
      </main>
    </div>
  );
}


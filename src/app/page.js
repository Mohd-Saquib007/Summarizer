"use client";

import React, { useState } from 'react';

const App = () => {
  const [inputText, setInputText] = useState('');
  const [summary, setSummary] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleSummarize = async () => {
    
    setSummary('');
    setError(null);
    setIsLoading(true);

    try {
      const response = await fetch("http://localhost:5000/api/summarize", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({ text: inputText })
      });
      const data = await response.json();
      if (response.ok && data.summary) {
        setSummary(data.summary);
      } else {
        setError(data.error || "Unknown error occurred.");
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-100 flex items-center justify-center p-4 sm:p-6 lg:p-8 font-sans">
      <div className="w-full max-w-4xl bg-white p-6 sm:p-8 rounded-2xl shadow-lg border border-gray-200">
        <h1 className="text-3xl sm:text-4xl font-extrabold text-center text-gray-800 mb-2">
          Text Summarizer
        </h1>
        <p className="text-sm sm:text-base text-center text-gray-500 mb-8">
          Enter a long paragraph to summarize.
        </p>

        {/* Input Text Area */}
        <div className="mb-6">
          <label htmlFor="inputText" className="block text-gray-700 text-sm font-semibold mb-2">
            Long Paragraph
          </label>
          <textarea
            id="inputText"
            className="w-full h-48 p-4 text-base text-gray-700 border border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 transition-shadow duration-200 resize-none"
            placeholder="Paste your text here..."
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
          ></textarea>
        </div>

        <div className="flex justify-center mb-8">
          <button
            onClick={handleSummarize}
            className="w-full sm:w-auto px-6 py-3 bg-blue-600 text-white font-bold rounded-xl shadow-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-opacity-50 transition-colors duration-200 disabled:bg-gray-400 disabled:cursor-not-allowed"
            disabled={!inputText.trim() || isLoading}
          >
            {isLoading ? (
              <svg className="animate-spin h-5 w-5 text-white inline-block mr-2" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
              </svg>
            ) : 'Summarize'}
          </button>
        </div>

        {/* Summary Output Section */}
        {summary && (
          <div className="bg-blue-50 p-6 rounded-xl border border-blue-200 shadow-inner">
            <h2 className="text-lg font-bold text-gray-800 mb-2">Summary</h2>
            <p className="text-gray-700 leading-relaxed whitespace-pre-wrap">
              {summary}
            </p>
          </div>
        )}

        {/* Error Message */}
        {error && (
          <div className="bg-red-100 p-4 rounded-xl border border-red-300 mt-4 text-red-700 text-sm text-center">
            <p>Error: {error}</p>
          </div>
        )}

      </div>
    </div>
  );
};

export default App;

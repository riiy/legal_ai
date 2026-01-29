import React from 'react';
import { Navbar } from './Navbar';

interface LandingPageProps {
  onGetStarted: () => void;
}

export const LandingPage: React.FC<LandingPageProps> = ({ onGetStarted }) => {
  return (
    <div data-testid="landing-page" className="min-h-screen bg-white">
      <Navbar onGetStarted={onGetStarted} />

      {/* Hero Section Shell */}
      <section className="py-20 text-center">
        <h1 className="text-5xl font-extrabold text-gray-900 mb-6">
          Smart Legal Help, Powered by AI
        </h1>
        <p className="text-xl text-gray-600 mb-10 max-w-2xl mx-auto">
          Get instant, professional legal analysis and connect with specialized lawyers.
        </p>
        <button 
          onClick={onGetStarted}
          className="bg-blue-600 text-white px-8 py-4 rounded-xl text-lg font-semibold hover:bg-blue-700 transition-colors"
        >
          Get Free AI Analysis
        </button>
      </section>
    </div>
  );
};
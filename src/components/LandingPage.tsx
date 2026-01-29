import React from 'react';

interface LandingPageProps {
  onGetStarted?: () => void;
}

export const LandingPage: React.FC<LandingPageProps> = ({ onGetStarted }) => {
  return (
    <div data-testid="landing-page" className="min-h-screen bg-white">
      {/* Navigation Bar Shell */}
      <nav className="border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16 items-center">
            <div className="flex items-center">
              <span className="text-xl font-bold text-blue-600">AI Legal</span>
            </div>
            <div className="hidden md:flex space-x-8">
              <a href="#how-it-works" className="text-gray-600 hover:text-blue-600">How it Works</a>
              <a href="#features" className="text-gray-600 hover:text-blue-600">Features</a>
              <a href="#lawyer-portal" className="text-gray-600 hover:text-indigo-600">Lawyer Portal</a>
            </div>
            <div className="flex space-x-4">
              <button onClick={onGetStarted} className="text-gray-600 hover:text-blue-600">Login</button>
              <button 
                onClick={onGetStarted}
                className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700"
              >
                Get Started
              </button>
            </div>
          </div>
        </div>
      </nav>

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
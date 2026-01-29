import React from 'react';
import { Button } from './ui/button';
import { Scale } from 'lucide-react';

interface NavbarProps {
  onGetStarted: () => void;
}

export const Navbar: React.FC<NavbarProps> = ({ onGetStarted }) => {
  return (
    <nav className="border-b bg-white/80 backdrop-blur-md sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between h-16 items-center">
          <div className="flex items-center gap-2">
            <Scale className="w-6 h-6 text-blue-600" />
            <span className="text-xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-600 to-indigo-600">
              AI Legal
            </span>
          </div>
          
          <div className="hidden md:flex space-x-8 items-center">
            <a href="#how-it-works" className="text-sm font-medium text-gray-600 hover:text-blue-600 transition-colors">
              How it Works
            </a>
            <a href="#features" className="text-sm font-medium text-gray-600 hover:text-blue-600 transition-colors">
              Features
            </a>
            <a href="#lawyer-portal" className="text-sm font-medium text-gray-600 hover:text-indigo-600 transition-colors">
              Lawyer Portal
            </a>
          </div>

          <div className="flex items-center gap-4">
            <Button variant="ghost" onClick={onGetStarted}>
              Login
            </Button>
            <Button onClick={onGetStarted}>
              Get Started
            </Button>
          </div>
        </div>
      </div>
    </nav>
  );
};

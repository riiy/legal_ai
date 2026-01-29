import React from 'react';
import { Button } from './ui/button';
import { Scale, Menu } from 'lucide-react';
import {
  Sheet,
  SheetContent,
  SheetTrigger,
} from "./ui/sheet";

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
            <span className="text-xl font-bold text-blue-600">
              AI Legal
            </span>
          </div>
          
          {/* Desktop Navigation */}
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
            <div className="hidden md:flex items-center gap-4">
              <Button variant="ghost" onClick={onGetStarted}>
                Login
              </Button>
              <Button onClick={onGetStarted}>
                Get Started
              </Button>
            </div>

            {/* Mobile Menu */}
            <div className="md:hidden">
              <Sheet>
                <SheetTrigger asChild>
                  <Button variant="ghost" size="icon">
                    <Menu className="h-6 w-6" />
                  </Button>
                </SheetTrigger>
                <SheetContent>
                  <div className="flex flex-col gap-6 mt-6">
                    <a href="#how-it-works" className="text-lg font-medium text-gray-600 hover:text-blue-600">
                      How it Works
                    </a>
                    <a href="#features" className="text-lg font-medium text-gray-600 hover:text-blue-600">
                      Features
                    </a>
                    <a href="#lawyer-portal" className="text-lg font-medium text-gray-600 hover:text-indigo-600">
                      Lawyer Portal
                    </a>
                    <hr className="border-gray-100" />
                    <Button variant="ghost" onClick={onGetStarted} className="w-full justify-start">
                      Login
                    </Button>
                    <Button onClick={onGetStarted} className="w-full">
                      Get Started
                    </Button>
                  </div>
                </SheetContent>
              </Sheet>
            </div>
          </div>
        </div>
      </div>
    </nav>
  );
};

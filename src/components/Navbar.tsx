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
              如何运作
            </a>
            <a href="#features" className="text-sm font-medium text-gray-600 hover:text-blue-600 transition-colors">
              核心功能
            </a>
            <a href="#lawyer-portal" className="text-sm font-medium text-gray-600 hover:text-indigo-600 transition-colors">
              律师入驻
            </a>
          </div>

          <div className="flex items-center gap-4">
            <div className="hidden md:flex items-center gap-4">
              <Button variant="ghost" onClick={onGetStarted}>
                登录
              </Button>
              <Button onClick={onGetStarted}>
                立即开始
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
                      如何运作
                    </a>
                    <a href="#features" className="text-lg font-medium text-gray-600 hover:text-blue-600">
                      核心功能
                    </a>
                    <a href="#lawyer-portal" className="text-lg font-medium text-gray-600 hover:text-indigo-600">
                      律师入驻
                    </a>
                    <hr className="border-gray-100" />
                    <Button variant="ghost" onClick={onGetStarted} className="w-full justify-start">
                      登录
                    </Button>
                    <Button onClick={onGetStarted} className="w-full">
                      立即开始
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

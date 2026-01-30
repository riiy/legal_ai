import React from 'react';
import { Button } from './ui/button';
import { Scale, Menu, BookOpen, Zap, Briefcase, LogIn, Sparkles } from 'lucide-react';
import {
  Sheet,
  SheetContent,
  SheetTrigger,
  SheetTitle,
  SheetDescription,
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
                <SheetContent className="bg-white p-0 border-l border-gray-100 w-[300px] sm:w-[400px]">
                  <SheetTitle className="sr-only">Mobile Navigation Menu</SheetTitle>
                  <SheetDescription className="sr-only">
                    Navigation options for mobile users
                  </SheetDescription>
                  
                  <div className="flex flex-col h-full">
                    {/* Header */}
                    <div className="p-6 border-b border-gray-100 flex items-center gap-2 bg-white/50 backdrop-blur-sm">
                       <div className="w-8 h-8 bg-blue-50 rounded-lg flex items-center justify-center">
                          <Scale className="w-5 h-5 text-blue-600" />
                       </div>
                       <span className="text-lg font-bold text-gray-900">AI Legal</span>
                    </div>

                    {/* Links */}
                    <div className="flex-1 overflow-y-auto py-6 px-4 flex flex-col gap-2">
                      <a href="#how-it-works" className="flex items-center gap-4 px-4 py-3.5 text-base font-medium text-gray-700 rounded-xl hover:bg-gray-50 hover:text-blue-600 transition-all group active:scale-95 duration-200">
                         <div className="w-10 h-10 rounded-xl bg-blue-50 text-blue-600 flex items-center justify-center group-hover:bg-blue-600 group-hover:text-white transition-all shadow-sm">
                            <BookOpen className="w-5 h-5" />
                         </div>
                         <div className="flex flex-col">
                           <span>如何运作</span>
                           <span className="text-xs text-gray-400 font-normal">了解服务流程</span>
                         </div>
                      </a>
                      
                      <a href="#features" className="flex items-center gap-4 px-4 py-3.5 text-base font-medium text-gray-700 rounded-xl hover:bg-gray-50 hover:text-purple-600 transition-all group active:scale-95 duration-200">
                         <div className="w-10 h-10 rounded-xl bg-purple-50 text-purple-600 flex items-center justify-center group-hover:bg-purple-600 group-hover:text-white transition-all shadow-sm">
                            <Zap className="w-5 h-5" />
                         </div>
                         <div className="flex flex-col">
                           <span>核心功能</span>
                           <span className="text-xs text-gray-400 font-normal">AI 深度分析</span>
                         </div>
                      </a>
                      
                      <a href="#lawyer-portal" className="flex items-center gap-4 px-4 py-3.5 text-base font-medium text-gray-700 rounded-xl hover:bg-gray-50 hover:text-indigo-600 transition-all group active:scale-95 duration-200">
                         <div className="w-10 h-10 rounded-xl bg-indigo-50 text-indigo-600 flex items-center justify-center group-hover:bg-indigo-600 group-hover:text-white transition-all shadow-sm">
                            <Briefcase className="w-5 h-5" />
                         </div>
                         <div className="flex flex-col">
                           <span>律师入驻</span>
                           <span className="text-xs text-gray-400 font-normal">专业律师通道</span>
                         </div>
                      </a>
                    </div>

                    {/* Footer / Actions */}
                    <div className="p-6 border-t border-gray-100 bg-gray-50/50 space-y-3">
                        <Button variant="outline" onClick={onGetStarted} className="w-full justify-center h-12 text-base font-medium border-gray-200 bg-white hover:bg-gray-50 hover:text-blue-600 hover:border-blue-100 shadow-sm transition-all">
                           <LogIn className="w-4 h-4 mr-2" />
                           登录
                        </Button>
                        <Button onClick={onGetStarted} className="w-full justify-center h-12 text-base font-medium shadow-lg shadow-blue-600/20 bg-blue-600 hover:bg-blue-700 hover:shadow-blue-600/30 transition-all">
                           <Sparkles className="w-4 h-4 mr-2" />
                           立即开始
                        </Button>
                    </div>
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

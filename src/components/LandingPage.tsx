import React from 'react';
import { Navbar } from './Navbar';
import { Button } from './ui/button';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from './ui/card';
import { Badge } from './ui/badge';
import { Progress } from './ui/progress';
import { Bot, Shield, Zap, CheckCircle2, MessageSquare } from 'lucide-react';

interface LandingPageProps {
  onGetStarted: () => void;
}

const AIPreviewMockup = () => {
  return (
    <div className="relative max-w-4xl mx-auto mt-16 px-4">
      <div className="absolute -inset-1 bg-gradient-to-r from-blue-600 to-indigo-600 rounded-2xl blur opacity-20" />
      <Card className="relative bg-white/80 backdrop-blur-sm border-gray-100 shadow-2xl overflow-hidden">
        <CardHeader className="border-b bg-gray-50/50 pb-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center">
                <Bot className="w-5 h-5 text-white" />
              </div>
              <div>
                <CardTitle className="text-sm font-semibold">AI 案件深度分析</CardTitle>
                <CardDescription className="text-xs">实时生成的法律评估报告</CardDescription>
              </div>
            </div>
            <Badge variant="outline" className="bg-green-50 text-green-700 border-green-200 gap-1">
              <Zap className="w-3 h-3" />
              智能推荐
            </Badge>
          </div>
        </CardHeader>
        <CardContent className="pt-6 space-y-6">
          {/* Analysis Summary */}
          <div className="grid md:grid-cols-2 gap-6">
            <div className="space-y-4">
              <div className="space-y-2">
                <div className="flex justify-between text-sm font-medium">
                  <span className="text-gray-600">胜诉概率预测</span>
                  <span className="text-blue-600">85%</span>
                </div>
                <Progress value={85} className="h-2" />
              </div>
              
              <div className="p-4 bg-blue-50/50 rounded-xl border border-blue-100">
                <h4 className="text-xs font-semibold text-blue-900 mb-2 flex items-center gap-1">
                  <MessageSquare className="w-3 h-3" />
                  案件摘要
                </h4>
                <p className="text-sm text-blue-800 leading-relaxed">
                  基于您提供的劳动合同及解约通知书，初步判定为“违法解除劳动关系”。证据链完整，符合《劳动合同法》第48条规定。
                </p>
              </div>
            </div>

            <div className="space-y-4">
              <h4 className="text-xs font-semibold text-gray-500 uppercase tracking-wider">法律领域分类</h4>
              <div className="flex flex-wrap gap-2">
                <Badge variant="secondary" className="bg-gray-100">劳动争议</Badge>
                <Badge variant="secondary" className="bg-gray-100">合同法</Badge>
                <Badge variant="secondary" className="bg-gray-100">员工赔偿</Badge>
              </div>

              <div className="space-y-3">
                <h4 className="text-xs font-semibold text-gray-500 uppercase tracking-wider">核心评估建议</h4>
                <ul className="space-y-2">
                  <li className="flex items-start gap-2 text-sm text-gray-600">
                    <CheckCircle2 className="w-4 h-4 text-green-500 mt-0.5" />
                    建议提起劳动仲裁申请双倍赔偿金。
                  </li>
                  <li className="flex items-start gap-2 text-sm text-gray-600">
                    <CheckCircle2 className="w-4 h-4 text-green-500 mt-0.5" />
                    保留所有沟通记录作为核心证据。
                  </li>
                </ul>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export const LandingPage: React.FC<LandingPageProps> = ({ onGetStarted }) => {
  return (
    <div data-testid="landing-page" className="min-h-screen bg-white">
      <Navbar onGetStarted={onGetStarted} />

      {/* Hero Section */}
      <section className="relative pt-20 pb-16 lg:pt-32 lg:pb-24 overflow-hidden">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 relative z-10">
          <div className="text-center">
            <h1 className="text-4xl md:text-6xl font-extrabold text-gray-900 tracking-tight mb-6">
              Smart Legal Help,{" "}
              <span className="text-blue-600 bg-clip-text">Powered by AI</span>
            </h1>
            <p className="text-lg md:text-xl text-gray-600 mb-10 max-w-2xl mx-auto leading-relaxed">
              Get instant, professional legal analysis and connect with specialized lawyers. 
              Our AI-driven platform simplifies your legal journey with precision and speed.
            </p>
            <div className="flex flex-col sm:flex-row justify-center gap-4">
              <Button 
                size="lg" 
                onClick={onGetStarted}
                className="text-lg px-8 py-6 rounded-xl shadow-lg shadow-blue-600/20 hover:scale-105 transition-all"
              >
                Get Free AI Analysis
              </Button>
              <Button 
                variant="outline" 
                size="lg"
                className="text-lg px-8 py-6 rounded-xl hover:bg-gray-50 transition-all"
                onClick={() => document.getElementById('features')?.scrollIntoView({ behavior: 'smooth' })}
              >
                Learn More
              </Button>
            </div>
          </div>

          {/* AI Preview Mockup */}
          <AIPreviewMockup />
        </div>

        {/* Background Decorative Elements */}
        <div className="absolute top-0 left-1/2 -translate-x-1/2 w-full h-full -z-0 pointer-events-none">
          <div className="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] bg-blue-50 rounded-full blur-3xl opacity-60 animate-pulse" />
          <div className="absolute bottom-[-10%] right-[-10%] w-[40%] h-[40%] bg-indigo-50 rounded-full blur-3xl opacity-60 animate-pulse" />
        </div>
      </section>
    </div>
  );
};
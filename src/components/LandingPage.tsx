import React from 'react';
import { Navbar } from './Navbar';
import { Button } from './ui/button';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from './ui/card';
import { Badge } from './ui/badge';
import { Progress } from './ui/progress';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';
import { Bot, Shield, Zap, CheckCircle2, MessageSquare, ClipboardList, Search, UserCheck, Scale, Mail, Phone, MapPin, Github, Twitter, Linkedin } from 'lucide-react';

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

      {/* Features & Benefits Section */}
      <section id="features" className="py-24 bg-gray-50/50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-4xl font-bold text-gray-900 mb-4">
              为什么选择 AI 法律助手？
            </h2>
            <p className="text-gray-600 max-w-2xl mx-auto">
              结合先进的人工智能技术与专业的法律人才库，为您提供高效、平价且可靠的法律服务。
            </p>
          </div>

          <div className="grid md:grid-cols-3 gap-8">
            <div className="bg-white p-8 rounded-2xl border border-gray-100 shadow-sm hover:shadow-md transition-shadow">
              <div className="w-12 h-12 bg-blue-100 text-blue-600 rounded-xl flex items-center justify-center mb-6">
                <Bot className="w-6 h-6" />
              </div>
              <h3 className="text-xl font-semibold mb-3">AI 案件深度分析</h3>
              <p className="text-gray-600 leading-relaxed">
                只需几分钟即可获得详尽的法律评估，包括胜诉率预测、案件核心争议点及针对性的法律建议。
              </p>
            </div>

            <div className="bg-white p-8 rounded-2xl border border-gray-100 shadow-sm hover:shadow-md transition-shadow">
              <div className="w-12 h-12 bg-indigo-100 text-indigo-600 rounded-xl flex items-center justify-center mb-6">
                <Shield className="w-6 h-6" />
              </div>
              <h3 className="text-xl font-semibold mb-3">专业律师匹配</h3>
              <p className="text-gray-600 leading-relaxed">
                基于 AI 分析结果，为您精准推荐在相关领域具有丰富经验的执业律师，确保沟通有的放矢。
              </p>
            </div>

            <div className="bg-white p-8 rounded-2xl border border-gray-100 shadow-sm hover:shadow-md transition-shadow">
              <div className="w-12 h-12 bg-purple-100 text-purple-600 rounded-xl flex items-center justify-center mb-6">
                <Zap className="w-6 h-6" />
              </div>
              <h3 className="text-xl font-semibold mb-3">积分奖励体系</h3>
              <p className="text-gray-600 leading-relaxed">
                通过日常签到和邀请好友轻松赚取积分。律师可使用积分获取高质量案源，实现多方共赢。
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* How It Works Section */}
      <section id="how-it-works" className="py-24 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-4xl font-bold text-gray-900 mb-4">
              简单三步，解决您的法律难题
            </h2>
            <p className="text-gray-600 max-w-2xl mx-auto">
              无论您是寻求帮助的个人，还是寻找案源的律师，我们都为您准备了顺畅的操作流程。
            </p>
          </div>

          <Tabs defaultValue="user" className="w-full">
            <div className="flex justify-center mb-12">
              <TabsList className="grid w-[400px] grid-cols-2">
                <TabsTrigger value="user">我是咨询者</TabsTrigger>
                <TabsTrigger value="lawyer">我是律师</TabsTrigger>
              </TabsList>
            </div>

            <TabsContent value="user">
              <div className="grid md:grid-cols-3 gap-12">
                <div className="text-center">
                  <div className="w-16 h-16 bg-blue-50 text-blue-600 rounded-full flex items-center justify-center mx-auto mb-6 border-2 border-blue-100 relative">
                    <span className="absolute -top-2 -right-2 w-8 h-8 bg-blue-600 text-white rounded-full flex items-center justify-center text-sm font-bold">1</span>
                    <MessageSquare className="w-8 h-8" />
                  </div>
                  <h3 className="text-xl font-bold mb-3">描述法律问题</h3>
                  <p className="text-gray-600">通过对话或上传文件详细说明您遇到的法律困扰。</p>
                </div>

                <div className="text-center">
                  <div className="w-16 h-16 bg-indigo-50 text-indigo-600 rounded-full flex items-center justify-center mx-auto mb-6 border-2 border-indigo-100 relative">
                    <span className="absolute -top-2 -right-2 w-8 h-8 bg-indigo-600 text-white rounded-full flex items-center justify-center text-sm font-bold">2</span>
                    <Bot className="w-8 h-8" />
                  </div>
                  <h3 className="text-xl font-bold mb-3">获取 AI 深度分析</h3>
                  <p className="text-gray-600">AI 引擎将实时生成专业的法律评估报告，为您提供决策参考。</p>
                </div>

                <div className="text-center">
                  <div className="w-16 h-16 bg-purple-50 text-purple-600 rounded-full flex items-center justify-center mx-auto mb-6 border-2 border-purple-100 relative">
                    <span className="absolute -top-2 -right-2 w-8 h-8 bg-purple-600 text-white rounded-full flex items-center justify-center text-sm font-bold">3</span>
                    <UserCheck className="w-8 h-8" />
                  </div>
                  <h3 className="text-xl font-bold mb-3">匹配心仪律师</h3>
                  <p className="text-gray-600">根据分析结果，您可以直接联系为您精准推荐的专业律师。</p>
                </div>
              </div>
            </TabsContent>

            <TabsContent value="lawyer">
              <div className="grid md:grid-cols-3 gap-12">
                <div className="text-center">
                  <div className="w-16 h-16 bg-green-50 text-green-600 rounded-full flex items-center justify-center mx-auto mb-6 border-2 border-green-100 relative">
                    <span className="absolute -top-2 -right-2 w-8 h-8 bg-green-600 text-white rounded-full flex items-center justify-center text-sm font-bold">1</span>
                    <ClipboardList className="w-8 h-8" />
                  </div>
                  <h3 className="text-xl font-bold mb-3">入驻并验证身份</h3>
                  <p className="text-gray-600">提交执业证件信息，完成实名认证，开启智能获客之旅。</p>
                </div>

                <div className="text-center">
                  <div className="w-16 h-16 bg-teal-50 text-teal-600 rounded-full flex items-center justify-center mx-auto mb-6 border-2 border-teal-100 relative">
                    <span className="absolute -top-2 -right-2 w-8 h-8 bg-teal-600 text-white rounded-full flex items-center justify-center text-sm font-bold">2</span>
                    <Search className="w-8 h-8" />
                  </div>
                  <h3 className="text-xl font-bold mb-3">浏览高质量案源</h3>
                  <p className="text-gray-600">在公海池查看 AI 预分析后的案件摘要，锁定目标客户。</p>
                </div>

                <div className="text-center">
                  <div className="w-16 h-16 bg-orange-50 text-orange-600 rounded-full flex items-center justify-center mx-auto mb-6 border-2 border-orange-100 relative">
                    <span className="absolute -top-2 -right-2 w-8 h-8 bg-orange-600 text-white rounded-full flex items-center justify-center text-sm font-bold">3</span>
                    <Zap className="w-8 h-8" />
                  </div>
                  <h3 className="text-xl font-bold mb-3">使用积分抢单</h3>
                  <p className="text-gray-600">消耗少量积分获取详细案情 and 联系方式，高效转化案源。</p>
                </div>
              </div>
            </TabsContent>
          </Tabs>
        </div>
      </section>

      {/* Stats & Trust Section */}
      <section className="py-24 bg-blue-600 text-white overflow-hidden relative">
        <div className="absolute top-0 left-0 w-full h-full opacity-10 pointer-events-none">
          <svg className="w-full h-full" viewBox="0 0 100 100" preserveAspectRatio="none">
            <path d="M0 100 C 20 0 50 0 100 100 Z" fill="white" />
          </svg>
        </div>
        
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 relative z-10">
          <div className="grid md:grid-cols-3 gap-12 text-center">
            <div>
              <div className="text-4xl md:text-5xl font-extrabold mb-2">10,000+</div>
              <div className="text-blue-100 font-medium uppercase tracking-wider text-sm">已分析案件</div>
            </div>
            <div>
              <div className="text-4xl md:text-5xl font-extrabold mb-2">500+</div>
              <div className="text-blue-100 font-medium uppercase tracking-wider text-sm">入驻认证律师</div>
            </div>
            <div>
              <div className="text-4xl md:text-5xl font-extrabold mb-2">98%</div>
              <div className="text-blue-100 font-medium uppercase tracking-wider text-sm">AI 评估准确率</div>
            </div>
          </div>
                </div>
              </section>
        
              {/* Footer */}
              <footer className="bg-gray-900 text-gray-300 pt-16 pb-8">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                  <div className="grid md:grid-cols-4 gap-12 mb-12">
                    <div className="col-span-1 md:col-span-1">
                      <div className="flex items-center gap-2 mb-6">
                        <Scale className="w-8 h-8 text-blue-500" />
                        <span className="text-xl font-bold text-white">AI Legal</span>
                      </div>
                      <p className="text-sm leading-relaxed mb-6">
                        利用先进的 AI 技术，为您提供即时、专业、可负担的法律初步评估，连接人与正义。
                      </p>
                      <div className="flex gap-4">
                        <a href="#" className="hover:text-blue-500 transition-colors"><Twitter className="w-5 h-5" /></a>
                        <a href="#" className="hover:text-blue-500 transition-colors"><Linkedin className="w-5 h-5" /></a>
                        <a href="#" className="hover:text-blue-500 transition-colors"><Github className="w-5 h-5" /></a>
                      </div>
                    </div>
        
                    <div>
                      <h4 className="text-white font-semibold mb-6">快速链接</h4>
                      <ul className="space-y-4 text-sm">
                        <li><a href="#how-it-works" className="hover:text-blue-500 transition-colors">如何运作</a></li>
                        <li><a href="#features" className="hover:text-blue-500 transition-colors">核心功能</a></li>
                        <li><button onClick={onGetStarted} className="hover:text-blue-500 transition-colors">开始咨询</button></li>
                        <li><a href="#lawyer-portal" className="hover:text-blue-500 transition-colors">律师入驻</a></li>
                      </ul>
                    </div>
        
                    <div>
                      <h4 className="text-white font-semibold mb-6">法律条款</h4>
                      <ul className="space-y-4 text-sm">
                        <li><a href="#" className="hover:text-blue-500 transition-colors">使用协议</a></li>
                        <li><a href="#" className="hover:text-blue-500 transition-colors">隐私政策</a></li>
                        <li><a href="#" className="hover:text-blue-500 transition-colors">免责声明</a></li>
                        <li><a href="#" className="hover:text-blue-500 transition-colors">退款规则</a></li>
                      </ul>
                    </div>
        
                    <div>
                      <h4 className="text-white font-semibold mb-6">联系我们</h4>
                      <ul className="space-y-4 text-sm">
                        <li className="flex items-center gap-3">
                          <Mail className="w-4 h-4 text-blue-500" />
                          support@ailegal.com
                        </li>
                        <li className="flex items-center gap-3">
                          <Phone className="w-4 h-4 text-blue-500" />
                          400-123-4567
                        </li>
                        <li className="flex items-start gap-3">
                          <MapPin className="w-4 h-4 text-blue-500 mt-0.5" />
                          北京市朝阳区法律科技大厦 88 层
                        </li>
                      </ul>
                    </div>
                  </div>
        
                  <div className="border-t border-gray-800 pt-8 flex flex-col md:flex-row justify-between items-center gap-4">
                    <p className="text-xs">
                      © 2026 AI法律助手 版权所有 | 京ICP备12345678号
                    </p>
                    <p className="text-xs text-gray-500">
                      提示：AI 评估仅供参考，不构成正式法律意见。
                    </p>
                  </div>
                </div>
              </footer>
            </div>
          );
        };
        
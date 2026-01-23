import { useState, useRef, useEffect } from 'react';
import { Send, MessageCircle, Sparkles } from 'lucide-react';

interface Message {
  role: 'user' | 'assistant';
  content: string;
}

interface ProblemDescriptionProps {
  conversation: Message[];
  onUpdateConversation: (conversation: Message[]) => void;
  onNext: () => void;
}

export function ProblemDescription({
  conversation,
  onUpdateConversation,
  onNext,
}: ProblemDescriptionProps) {
  const [input, setInput] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [conversation]);

  // Initialize with welcome message
  useEffect(() => {
    if (conversation.length === 0) {
      const welcomeMessage: Message = {
        role: 'assistant',
        content:
          '您好！我是AI法律助手。请告诉我您遇到的法律问题，我会帮您理清头绪。比如"我在健身房摔伤了"、"房东不退押金"等等。',
      };
      onUpdateConversation([welcomeMessage]);
    }
  }, []);

  const getAIResponse = (userMessage: string): string => {
    const lowerMessage = userMessage.toLowerCase();

    // Simulate AI asking follow-up questions
    if (conversation.length <= 2) {
      if (lowerMessage.includes('健身房') || lowerMessage.includes('摔伤')) {
        return '我理解了，您在健身房受伤了。请问：\n1. 事故发生的具体时间和地点？\n2. 您受伤的原因是什么（设备故障、地面湿滑等）？\n3. 当时是否有工作人员在场？\n4. 您是否及时就医？伤势如何？';
      } else if (lowerMessage.includes('房东') || lowerMessage.includes('押金')) {
        return '明白了，您遇到了押金纠纷。请告诉我：\n1. 租赁合同中关于押金退还的约定是什么？\n2. 您退租时房屋状况如何？\n3. 房东给出的不退押金理由是什么？\n4. 您有保留当初入住和退租时的照片证据吗？';
      } else if (lowerMessage.includes('工伤') || lowerMessage.includes('受伤')) {
        return '您提到了工作中受伤的情况。我需要了解：\n1. 事故发生的时间、地点和经过？\n2. 您与单位是否签订了劳动合同？\n3. 单位是否为您缴纳了工伤保险？\n4. 受伤后单位的处理态度如何？';
      } else {
        return '好的，我记录了您的问题。能否详细说说具体发生了什么？包括时间、地点、涉及的人员以及事情的经过？';
      }
    } else if (conversation.length <= 4) {
      return '感谢您提供的详细信息。还有几个问题：\n1. 您是否保留了相关证据（照片、视频、聊天记录等）？\n2. 对方目前的态度如何？\n3. 您希望通过法律途径达成什么目标（赔偿、道歉、其他）？';
    } else {
      return '非常好！我已经基本了解了您的情况。根据您描述的问题，我建议您准备以下证据材料。现在让我们进入下一步，整理您的证据清单。';
    }
  };

  const handleSend = () => {
    if (!input.trim()) return;

    const userMessage: Message = { role: 'user', content: input };
    const newConversation = [...conversation, userMessage];
    onUpdateConversation(newConversation);
    setInput('');
    setIsTyping(true);

    // Simulate AI response delay
    setTimeout(() => {
      const aiResponse = getAIResponse(input);
      const assistantMessage: Message = {
        role: 'assistant',
        content: aiResponse,
      };
      onUpdateConversation([...newConversation, assistantMessage]);
      setIsTyping(false);
    }, 1000);
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
      {/* Header */}
      <div className="bg-gradient-to-r from-blue-600 to-blue-700 text-white px-6 py-4">
        <div className="flex items-center gap-3">
          <MessageCircle className="w-6 h-6" />
          <div>
            <h2 className="font-semibold">第一步：描述您的法律问题</h2>
            <p className="text-sm text-blue-100 mt-1">
              像聊天一样告诉我您的困扰，我会通过提问帮您理清问题
            </p>
          </div>
        </div>
      </div>

      {/* Messages */}
      <div className="h-[500px] overflow-y-auto p-6 space-y-4 bg-gray-50">
        {conversation.map((message, index) => (
          <div
            key={index}
            className={`flex ${
              message.role === 'user' ? 'justify-end' : 'justify-start'
            }`}
          >
            <div
              className={`max-w-[80%] rounded-2xl px-4 py-3 ${
                message.role === 'user'
                  ? 'bg-blue-600 text-white'
                  : 'bg-white border border-gray-200 text-gray-800'
              }`}
            >
              {message.role === 'assistant' && (
                <div className="flex items-center gap-2 mb-2">
                  <Sparkles className="w-4 h-4 text-blue-600" />
                  <span className="text-xs font-medium text-blue-600">
                    AI助手
                  </span>
                </div>
              )}
              <p className="whitespace-pre-wrap">{message.content}</p>
            </div>
          </div>
        ))}

        {isTyping && (
          <div className="flex justify-start">
            <div className="bg-white border border-gray-200 rounded-2xl px-4 py-3">
              <div className="flex items-center gap-2">
                <div className="flex gap-1">
                  <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" />
                  <span
                    className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"
                    style={{ animationDelay: '0.1s' }}
                  />
                  <span
                    className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"
                    style={{ animationDelay: '0.2s' }}
                  />
                </div>
                <span className="text-sm text-gray-500">AI正在思考...</span>
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <div className="border-t border-gray-200 p-4 bg-white">
        <div className="flex gap-3">
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyPress}
            placeholder="输入您的问题或回答..."
            className="flex-1 resize-none border border-gray-300 rounded-lg px-4 py-3 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            rows={3}
          />
          <button
            onClick={handleSend}
            disabled={!input.trim()}
            className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors flex items-center gap-2"
          >
            <Send className="w-5 h-5" />
            发送
          </button>
        </div>

        {conversation.length >= 5 && (
          <div className="mt-4 pt-4 border-t border-gray-200">
            <button
              onClick={onNext}
              className="w-full px-6 py-3 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors font-medium"
            >
              信息已充分，进入下一步 →
            </button>
          </div>
        )}
      </div>
    </div>
  );
}

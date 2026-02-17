import React from 'react';
import { createPortal } from 'react-dom';
import { Square, X, Mic } from 'lucide-react';

interface VoiceInputModalProps {
  isOpen: boolean;
  onClose: () => void;
  transcript: string;
  interimTranscript: string;
  isRecording: boolean;
  onStopRecording: () => void;
}

export function VoiceInputModal({
  isOpen,
  onClose,
  transcript,
  interimTranscript,
  isRecording,
  onStopRecording,
}: VoiceInputModalProps) {
  const scrollRef = React.useRef<HTMLDivElement>(null);
  const [mounted, setMounted] = React.useState(false);

  React.useEffect(() => {
    setMounted(true);
  }, []);

  React.useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [transcript, interimTranscript]);

  if (!isOpen || !mounted) return null;

  console.log('[VoiceInputModal] Rendering portal to document.body');

  const modalContent = (
    <div
      style={{
        position: 'fixed',
        top: 0,
        left: 0,
        width: '100vw',
        height: '100vh',
        zIndex: 999999,
        backgroundColor: '#0a0a0a',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'space-between',
        padding: '48px 24px',
        overflow: 'hidden',
        touchAction: 'none',
      }}
    >
      {/* Top Banner Decoration */}
      <div className="absolute top-0 left-0 w-full h-1 bg-blue-600 shadow-[0_0_15px_rgba(37,99,235,0.5)]" />

      {/* Top: Close Button */}
      <div className="w-full flex justify-end max-w-5xl">
        <button
          onClick={onClose}
          className="p-4 text-white/40 hover:text-white hover:bg-white/10 rounded-full transition-all"
          aria-label="关闭"
        >
          <X size={40} />
        </button>
      </div>

      {/* Middle: Text Recognition Area */}
      <div className="flex-1 w-full max-w-5xl flex flex-col items-center justify-center min-h-0">
        <div
          ref={scrollRef}
          className="w-full max-h-[50vh] overflow-y-auto no-scrollbar flex flex-col items-center py-8"
        >
          {!isRecording && !transcript ? (
            <div className="flex flex-col items-center gap-10">
              <div className="w-24 h-24 bg-blue-600 rounded-full flex items-center justify-center animate-pulse shadow-[0_0_50px_rgba(37,99,235,0.4)]">
                <Mic size={48} color="white" />
              </div>
              <div className="text-center space-y-4">
                <h2 className="text-white text-4xl font-bold tracking-tight">
                  请授权麦克风
                </h2>
                <p className="text-white/40 text-xl font-medium tracking-[0.2em]">
                  正在准备您的语音输入...
                </p>
              </div>
            </div>
          ) : (
            <div className="w-full text-center px-4">
              <p className="text-white text-4xl md:text-7xl font-black leading-[1.2] tracking-tight break-words">
                {transcript || (
                  <span className="opacity-40 animate-pulse">正在聆听...</span>
                )}
                <span className="text-white/20 ml-2">{interimTranscript}</span>
              </p>
            </div>
          )}
        </div>
      </div>

      {/* Bottom: Stop Button Area */}
      <div className="w-full flex flex-col items-center gap-10">
        <div className="relative flex items-center justify-center">
          {/* Visual Feedback Rings */}
          {isRecording && (
            <>
              <div className="absolute w-24 h-24 bg-red-500/40 rounded-full animate-ping" />
              <div className="absolute w-24 h-24 bg-red-500/10 rounded-full animate-pulse scale-150" />
            </>
          )}

          <button
            onClick={onStopRecording}
            className="relative z-10 flex items-center justify-center w-32 h-32 bg-red-600 hover:bg-red-500 text-white rounded-full transition-all active:scale-95 shadow-[0_0_50px_rgba(220,38,38,0.5)]"
            aria-label="停止"
          >
            <Square size={48} fill="white" />
          </button>
        </div>

        <div className="flex flex-col items-center gap-2">
          <span className="text-white font-black text-sm tracking-[0.5em] uppercase opacity-60">
            {isRecording ? '点击结束录音' : 'INITIALIZING'}
          </span>
        </div>
      </div>
    </div>
  );

  return createPortal(modalContent, document.body);
}

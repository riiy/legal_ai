import React from 'react';
import { Square, X } from 'lucide-react';
import {
  Dialog,
  DialogContent,
  DialogPortal,
  DialogOverlay,
  DialogTitle,
  DialogDescription,
} from './ui/dialog';
import { cn } from './ui/utils';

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
  return (
    <Dialog open={isOpen} onOpenChange={(open) => !open && onClose()}>
      <DialogPortal>
        <DialogOverlay className="bg-black/40 backdrop-blur-md" />
        <DialogContent 
          className={cn(
            "fixed inset-0 z-50 flex flex-col items-center justify-center border-none bg-transparent p-0 shadow-none sm:max-w-none translate-x-0 translate-y-0 top-0 left-0",
            "data-[state=open]:animate-in data-[state=closed]:animate-out data-[state=closed]:fade-out-0 data-[state=open]:fade-in-0 data-[state=closed]:zoom-out-95 data-[state=open]:zoom-in-95"
          )}
        >
          <div className="sr-only">
            <DialogTitle>语音输入</DialogTitle>
            <DialogDescription>正在通过语音输入您的法律问题</DialogDescription>
          </div>
          
          <div className="flex flex-col items-center justify-center w-full max-w-2xl px-6">
            {/* Text Display */}
            <div className="w-full h-64 overflow-y-auto mb-12 flex flex-col items-center justify-end text-center">
              {!transcript && !interimTranscript ? (
                <p className="text-white/60 text-xl font-medium animate-pulse">
                  正在聆听...
                </p>
              ) : (
                <div className="space-y-2">
                  <p className="text-white text-2xl font-medium leading-relaxed">
                    {transcript}
                    <span className="text-white/50">{interimTranscript}</span>
                  </p>
                </div>
              )}
            </div>

            {/* Stop Button Area */}
            <div className="flex flex-col items-center gap-4">
              <div className="relative">
                {/* Ripple animation will go here in Phase 2 */}
                <button
                  onClick={onStopRecording}
                  className="relative z-10 flex items-center justify-center w-24 h-24 bg-red-600 hover:bg-red-700 text-white rounded-full transition-all active:scale-95 shadow-lg shadow-red-900/20"
                  aria-label="停止"
                >
                  <Square className="w-8 h-8 fill-current" />
                </button>
              </div>
              <span className="text-white/80 text-sm font-medium tracking-wider">点击停止</span>
            </div>
          </div>
        </DialogContent>
      </DialogPortal>
    </Dialog>
  );
}

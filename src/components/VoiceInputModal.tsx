import React from 'react';
import { Square } from 'lucide-react';
import {
  Dialog,
  DialogContent,
  DialogPortal,
  DialogOverlay,
  DialogTitle,
  DialogDescription,
} from './ui/dialog';
import { cn } from './ui/utils';
import { motion, AnimatePresence } from 'framer-motion';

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

  React.useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [transcript, interimTranscript]);

  return (
    <Dialog open={isOpen} onOpenChange={(open) => !open && onClose()}>
      <DialogPortal>
        <DialogOverlay className="bg-black/40 backdrop-blur-xl" />
        <DialogContent 
          className={cn(
            "fixed inset-0 z-50 flex flex-col items-center justify-center border-none bg-transparent p-0 shadow-none sm:max-w-none translate-x-0 translate-y-0 top-0 left-0 outline-none",
          )}
        >
          <div className="sr-only">
            <DialogTitle>语音输入</DialogTitle>
            <DialogDescription>正在通过语音输入您的法律问题</DialogDescription>
          </div>

          <AnimatePresence>
            {isOpen && (
              <motion.div
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 0.95 }}
                transition={{ duration: 0.2, ease: "easeOut" }}
                className="flex flex-col items-center justify-center w-full max-w-2xl px-6"
              >
                {/* Text Display */}
                <div 
                  ref={scrollRef}
                  className="w-full h-64 overflow-y-auto mb-12 flex flex-col items-center justify-end text-center scroll-smooth no-scrollbar"
                >
                  {!transcript && !interimTranscript ? (
                    <motion.p 
                      initial={{ opacity: 0 }}
                      animate={{ opacity: [0.4, 1, 0.4] }}
                      transition={{ duration: 2, repeat: Infinity }}
                      className="text-white text-xl font-medium"
                    >
                      正在聆听...
                    </motion.p>
                  ) : (
                    <div className="space-y-4 py-4">
                      <motion.p 
                        layout
                        initial={{ opacity: 0, y: 10 }}
                        animate={{ opacity: 1, y: 0 }}
                        className="text-white text-2xl font-medium leading-relaxed"
                      >
                        {transcript}
                        <motion.span 
                          animate={{ opacity: [0.3, 0.7, 0.3] }}
                          transition={{ duration: 1.5, repeat: Infinity }}
                          className="text-white/50"
                        >
                          {interimTranscript}
                        </motion.span>
                      </motion.p>
                    </div>
                  )}
                </div>

                {/* Stop Button Area */}
                <div className="flex flex-col items-center gap-4">
                  <div className="relative">
                    {/* Ripple/Pulse Animation */}
                    {isRecording && (
                      <>
                        <motion.div
                          animate={{
                            scale: [1, 1.5, 1],
                            opacity: [0.3, 0.1, 0.3],
                          }}
                          transition={{
                            duration: 2,
                            repeat: Infinity,
                            ease: "easeInOut",
                          }}
                          className="absolute inset-0 bg-red-500 rounded-full"
                        />
                        <motion.div
                          animate={{
                            scale: [1, 1.8, 1],
                            opacity: [0.2, 0, 0.2],
                          }}
                          transition={{
                            duration: 2,
                            repeat: Infinity,
                            ease: "easeInOut",
                            delay: 0.5,
                          }}
                          className="absolute inset-0 bg-red-500 rounded-full"
                        />
                      </>
                    )}
                    
                    <button
                      onClick={onStopRecording}
                      className="relative z-10 flex items-center justify-center w-24 h-24 bg-red-600 hover:bg-red-700 text-white rounded-full transition-all active:scale-95 shadow-lg shadow-red-900/40"
                      aria-label="停止"
                    >
                      <Square className="w-8 h-8 fill-current" />
                    </button>
                  </div>
                  <span className="text-white/80 text-sm font-medium tracking-wider">点击停止</span>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </DialogContent>
      </DialogPortal>
    </Dialog>
  );
}

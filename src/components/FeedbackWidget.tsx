import { useState } from 'react';
import { MessageSquare, X, Send, Star, Loader2 } from 'lucide-react';
import { Button } from './ui/button';
import { Textarea } from './ui/textarea';
import { Popover, PopoverContent, PopoverTrigger } from './ui/popover';
import { cn } from './ui/utils';
import { toast } from 'sonner';
import { useAuth } from '../contexts/AuthContext';
import { useLawyerAuth } from '../contexts/LawyerAuthContext';

interface FeedbackWidgetProps {
    variant?: 'fab' | 'tab' | 'bubble';
    userType?: 'user' | 'lawyer';
}

export function FeedbackWidget({ variant = 'fab', userType = 'user' }: FeedbackWidgetProps) {
    const [isOpen, setIsOpen] = useState(false);
    const [rating, setRating] = useState(0);
    const [content, setContent] = useState('');
    const [isSubmitting, setIsSubmitting] = useState(false);

    const { session: userSession } = useAuth();
    const { session: lawyerSession } = useLawyerAuth();

    const handleSubmit = async () => {
        if (!content.trim()) {
            toast.error('Please enter some feedback');
            return;
        }
        if (content.trim().length < 10) {
            toast.error('Feedback must be at least 10 characters long');
            return;
        }
        if (rating === 0) {
            toast.error('Please select a rating');
            return;
        }

        setIsSubmitting(true);
        try {
            const token = userType === 'lawyer' ? lawyerSession?.access_token : userSession?.access_token;

            if (!token) {
                // If checking from localStorage as fallback or just creating a public feedback if allowed?
                // But backend likely requires auth.
                // Let's try to grab from localStorage if session is null (e.g. if context sync is slow)
                // But context is usually reliable.
                throw new Error('Please login to submit feedback');
            }

            const response = await fetch('/api/feedback', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}`
                },
                body: JSON.stringify({
                    content,
                    rating,
                }),
            });

            if (!response.ok) {
                if (response.status === 429) {
                    throw new Error('Too many requests. Please try again later.');
                }
                throw new Error('Failed to submit feedback');
            }

            toast.success('Thank you for your feedback!');
            setIsOpen(false);
            setContent('');
            setRating(0);
        } catch (error) {
            console.error(error);
            toast.error(error instanceof Error ? error.message : 'Something went wrong');
        } finally {
            setIsSubmitting(false);
        }
    };

    const renderTrigger = () => {
        switch (variant) {
            case 'tab':
                return (
                    <Button
                        variant="secondary"
                        className="fixed bottom-0 right-8 rounded-b-none shadow-lg border-t border-x border-primary/20 hover:-translate-y-1 transition-transform z-50"
                        onClick={() => setIsOpen(true)}
                    >
                        <MessageSquare className="w-4 h-4 mr-2" />
                        Feedback
                    </Button>
                );
            case 'bubble':
                return (
                    <Button
                        className="fixed bottom-6 right-6 rounded-full shadow-lg z-50 px-6 h-12"
                        onClick={() => setIsOpen(true)}
                    >
                        <MessageSquare className="w-5 h-5 mr-2" />
                        Give Feedback
                    </Button>
                );
            case 'fab':
            default:
                return (
                    <Button
                        size="icon"
                        className="fixed bottom-6 right-6 h-14 w-14 rounded-full shadow-lg z-50 p-0"
                        onClick={() => setIsOpen(true)}
                    >
                        <MessageSquare className="w-6 h-6" />
                    </Button>
                );
        }
    };

    return (
        <Popover open={isOpen} onOpenChange={setIsOpen}>
            <PopoverTrigger asChild>
                {renderTrigger()}
            </PopoverTrigger>
            <PopoverContent className="w-80 mr-6 mb-6 p-0 overflow-hidden shadow-2xl border-0" side="top" align="end">
                <div className="bg-gradient-to-r from-indigo-600 to-purple-600 p-4 text-white flex items-center justify-between">
                    <div className="flex items-center gap-2">
                        <MessageSquare className="w-5 h-5" />
                        <h4 className="font-semibold">Send Feedback</h4>
                    </div>
                    <Button
                        variant="ghost"
                        size="icon"
                        className="h-6 w-6 text-white hover:bg-white/20 hover:text-white"
                        onClick={() => setIsOpen(false)}
                    >
                        <X className="w-4 h-4" />
                    </Button>
                </div>

                <div className="p-4 bg-white dark:bg-zinc-950 space-y-4">
                    <div className="text-center space-y-2">
                        <span className="text-sm text-muted-foreground">How was your experience?</span>
                        <div className="flex justify-center space-x-2">
                            {[1, 2, 3, 4, 5].map((star) => (
                                <button
                                    key={star}
                                    type="button"
                                    className="focus:outline-none transition-transform hover:scale-110 active:scale-95"
                                    onClick={() => setRating(star)}
                                >
                                    <Star
                                        className={cn(
                                            "w-8 h-8 transition-colors",
                                            star <= rating ? "fill-yellow-400 text-yellow-400" : "text-gray-200 dark:text-gray-700"
                                        )}
                                    />
                                </button>
                            ))}
                        </div>
                    </div>

                    <Textarea
                        placeholder="Tell us what you think (min 10 chars)..."
                        className="min-h-[100px] resize-none focus-visible:ring-indigo-500"
                        value={content}
                        onChange={(e) => setContent(e.target.value)}
                    />

                    <Button
                        className="w-full bg-indigo-600 hover:bg-indigo-700 text-white"
                        onClick={handleSubmit}
                        disabled={isSubmitting}
                    >
                        {isSubmitting ? (
                            <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                        ) : (
                            <Send className="w-4 h-4 mr-2" />
                        )}
                        Send Feedback
                    </Button>
                </div>
            </PopoverContent>
        </Popover>
    );
}

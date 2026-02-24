import { Check } from 'lucide-react';

interface Step {
  number: number;
  title: string;
}

interface StepIndicatorProps {
  steps: Step[];
  currentStep: number;
}

export function StepIndicator({ steps, currentStep }: StepIndicatorProps) {
  return (
    <div className="flex justify-between items-center w-full mb-8 mt-2">
      {steps.map((step, index) => (
        <div
          key={step.number}
          className={`flex items-center ${index < steps.length - 1 ? 'flex-1' : ''}`}
        >
          <div className="relative flex flex-col items-center justify-center">
            {/* Step Circle */}
            <div
              className={`w-10 h-10 rounded-full flex items-center justify-center transition-colors sm:w-10 sm:h-10 ${
                step.number < currentStep
                  ? 'bg-blue-600 text-white'
                  : step.number === currentStep
                    ? 'bg-blue-600 text-white ring-4 ring-blue-100'
                    : 'bg-gray-200 text-gray-500'
              }`}
            >
              {step.number < currentStep ? (
                <Check className="w-5 h-5" />
              ) : (
                <span>{step.number}</span>
              )}
            </div>

            {/* Step Title */}
            <div className="absolute top-12 left-1/2 -translate-x-1/2 text-center md:block hidden whitespace-nowrap">
              <p
                className={`text-sm ${
                  step.number === currentStep
                    ? 'text-blue-600 font-medium'
                    : step.number < currentStep
                      ? 'text-gray-700'
                      : 'text-gray-500'
                }`}
              >
                {step.title}
              </p>
            </div>
          </div>

          {/* Connecting Line */}
          {index < steps.length - 1 && (
            <div
              className={`flex-1 h-1 mx-2 sm:mx-4 transition-colors ${
                step.number < currentStep ? 'bg-blue-600' : 'bg-gray-200'
              }`}
            />
          )}
        </div>
      ))}
    </div>
  );
}

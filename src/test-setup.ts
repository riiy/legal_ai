// Polyfill for scrollIntoView in JSDOM test environment
if (typeof window !== 'undefined' && !HTMLElement.prototype.scrollIntoView) {
  HTMLElement.prototype.scrollIntoView = function () {
    // No-op implementation for tests
  };
}

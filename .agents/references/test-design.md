# Test Design

Follow applicable repository requirements for coverage and test conventions.

## Adding and maintaining tests

- **Coverage.** Add or adapt tests where they provide meaningful regression protection. Count existing tests that exercise the same condition and would catch the same regression.
- **Test layer.** Use the lowest layer that can exercise the behavior through the supported interface of the code that owns it. Move up a layer only when the test needs a capability such as wiring across components.
- **Browser.** Use a real browser when correctness depends on layout or native browser interactions.
- **End-to-end tests.** Add end-to-end tests only when explicitly requested. Maintain and repair existing end-to-end tests as needed, preserving their regression coverage.
- **Test removal.** Remove an existing test only when it is redundant, obsolete, flaky, or blocks legitimate refactoring. Explain why it was removed.

## Designing test cases

- Give each case one independently failing behavior. Split outcomes that can regress independently, even when they share setup. Keep assertions together when they establish one outcome, such as reporting a rejection and leaving data unchanged. Use named parameterized cases for representative inputs that exercise the same behavior.
- Choose inputs and assertions that would catch a plausible regression. Assert behavior through the supported interface. For example, to detect scaling from a rounded display value, use a sequence where recalculating from the original amount and scaling the rounded amount produce different results.

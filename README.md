# Which quote did the customer accept?

[Try the interactive quote desk](https://danieloconnor-ai.github.io/quote-revision-demo/)

**Try the stale-copy test.** Switch to Office and issue v2. Return to Customer and accept the open v1. The office holds the job. Open the latest quote and accept it to release the hold. Both roles use fictional data within the same browser session.

A contractor revises a quote after a survey. The customer still has the first version open. Should the office schedule the job?

This small Python example isolates one decision from that handover. For a single quote, the accepted revision and price must both match the office copy before scheduling can proceed. A mismatch goes to the office for review. All figures are fictional.

## Run locally

With Python 3.8 or later, run these commands from the repository root. The example uses only the standard library.

    python3 workflow.py
    python3 -m unittest -v

The first acceptance prints “Hold for office review”. The second prints “Ready to book”. The tests independently change the revision and the price, then check a matching acceptance.

## Scope

The example covers a decision within one quote. A production workflow also needs customer authentication, quote identity, persistent revision history and an atomic booking transition.

Built by Daniel at [HELIX London](https://helixlondon.co.uk/).

Run the browser decision tests with `node --test policy.test.mjs`. GitHub Actions runs both suites on pushes and pull requests.

The Python and JavaScript policies run the same cases from `quote_cases.json`, including a one-penny difference, a stale revision and an identical retry.

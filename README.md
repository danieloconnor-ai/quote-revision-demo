# Which quote did the customer accept?

[Try the interactive quote desk](https://danieloconnor-ai.github.io/quote-revision-demo/)

**Try the stale-copy test.** Switch to Office and issue v2. Return to Customer and accept the open v1. The office holds the job. Open the latest quote and accept it to release the hold. Both roles use fictional data within the same browser session.

A contractor revises a quote after a survey. The customer still has the first version open. Should the office schedule the job?

This small Python example isolates one decision from that handover. For a single quote, the accepted revision and price must both match the office copy before scheduling can proceed. A mismatch goes to the office for review. All figures are fictional.

## Run locally

With Python 3.8 or later, run these commands from the repository root. The example uses only the standard library.

    python3 workflow.py
    python3 -m unittest -v

The first acceptance prints “Hold for office review”. The second prints “Ready to book”. The shared cases cover matching and mismatched revisions and prices.

## Scope

The example covers a decision within one quote. A production workflow also needs customer authentication, quote identity, persistent revision history and an atomic booking transition.

Built by Daniel at [HELIX London](https://helixlondon.co.uk/).

Run the JavaScript decision tests with `node --test policy.test.mjs`. GitHub Actions runs both suites on pushes and pull requests.

The Python and JavaScript policies run the same cases from `quote_cases.json`, including a one-penny difference, a stale revision and an identical retry.

## Explore the engineering checks

Each example explains a recorded result before linking to the original GitHub Actions run. You can compare the options directly in your browser.

| Example | What would stop the release? |
| --- | --- |
| [CSV export](https://danieloconnor-ai.github.io/quote-revision-demo/hotfix.html) | A wrong total or a new column the importer cannot read |
| [Incremental builds](https://danieloconnor-ai.github.io/quote-revision-demo/rebuild.html) | Reusing an invoice after pricing changed |
| [Python builds](https://danieloconnor-ai.github.io/quote-revision-demo/reproducible-builds.html) | Different package fingerprints from the same code |
| [Release verification](https://danieloconnor-ai.github.io/quote-revision-demo/release-evidence.html) | A different package from the one tested |

## Contributing

Daniel O’Connor maintains this example. Python models the office decision. Native JavaScript lets visitors try both roles without a server. Keep amounts in integer pence. Add mismatches to the shared cases and check both implementations.

With Node 24 and Google Chrome installed, run `npm ci --ignore-scripts` then `node journey.mjs`. This runs locally without a server. It checks both acceptance orders, the hold, recovery, reset and four engineering examples at 320, 390 and 1280 pixels. For manual testing, serve the checkout with `python3 -m http.server 8000 --bind 127.0.0.1` and open http://127.0.0.1:8000/.

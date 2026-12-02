# Validation

Automated validation for the Traffic Control Studio redesign, 13 October 2026.

- 36 Python tests passed: authentication, OTP expiry/single use/rate limiting, demo/email separation, mocked TLS mail, model parity, additive migrations, profile/role controls, classroom isolation, submissions, reviews and protected attached experiments.
- Core frontend regressions passed: theme startup, role-aware navigation, signup/verification wiring, pending-approval behavior, unsaved preview, elapsed presenter clock and numerical/chart edge cases.
- 14 portal tests passed: escaped account content, profile PATCH payloads, effective permission controls, owner protection, settings booleans, classroom archiving, reviewed-work locking, attachment serialization, listener deduplication and stale-response races.
- Learning-tool regressions passed: answer validation/locking, account-separated local progress, attempt completion/retry/history, glossary searching and escaped highlighting.

The JavaScript checks use a controlled DOM harness. They verify logic and request contracts, not final browser layout. The integrated browser review should exercise signup, owner/faculty/student navigation, theme changes, simulations, a complete classroom submission/review cycle and narrow-screen layouts. Packaging should exclude runtime databases, secrets, credentials, caches and virtual environments.

Real internet email delivery has **not** been tested or configured: no SMTP provider credentials were supplied. The default launcher deliberately runs a labelled localhost demo OTP flow that sends no email. SMTP transport behavior is covered with mocked TLS/STARTTLS tests.

Run the automated checks from this folder using Python 3.12+ with the required libraries installed:

```powershell
python -m unittest discover -s tests -v
node tests/test_frontend.js
node --test tests/test_portal.js tests/test_decision_tools.js
node tests/test_learning_tools.js
```

Node.js is needed only for JavaScript checks, not to run the app. These checks validate the educational application; they do not establish suitability for controlling real roads.

## Redesign verification

- Five numerical Decision Sandbox tests passed: minimum-green blocking, accepted switches, arrival order, Bellman arithmetic, and invalid/overflow inputs.
- Separate admin shell routes pass, and anonymous admin data access is rejected.
- Browser checks exercised the redesigned overview, themes, decision presets, four Scenario Arena evaluations, and separate admin sections/experiment inspection.
- The final existing preview server connection became unavailable (dashboard fetch failed). Relaunch the packaged app before presenting. The final API verification used isolated Flask test clients, not that stale preview process.
- A browser viewport override did not take effect; narrow-screen visual verification remains outstanding. Responsive CSS is included.

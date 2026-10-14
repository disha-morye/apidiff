# APIDiff — API compatibility checker between versions

Domain: DevTools / QA | Stack: Python, Click, httpx

## Milestones

- M1: scaffold, CLI skeleton (click), request-spec YAML schema + validation
- M2: request engine (replay, retries, auth headers, timeouts)
- M3: response diffing (status codes, JSON schema drift, value changes, headers)
- M4: breaking-change classification (added/removed fields, type changes, error-code shifts)
- M5: reports — human-readable CLI table + machine-readable JSON
- M6: watch mode (poll both endpoints on interval, exit non-zero on regression)
- M7: test suite green (fixtures incl. recorded responses)
- M8: README with examples, LICENSE, tag v1.0.0

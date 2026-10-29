# APIDiff — API compatibility checker between versions

Domain: DevTools / QA | Stack: Python, Click, httpx

## Progress

- [x] M1: scaffold, CLI skeleton (click), request-spec YAML schema + validation
- [x] M2: request engine (replay, retries, auth headers, timeouts)
- [x] M3: response diffing (status codes, JSON schema drift, value changes, headers)
- [x] M4: breaking-change classification (added/removed fields, type changes, error-code shifts)
- [x] M5: reports — CLI table + JSON (report module + cli subcommand)
- [x] M6: watch mode (poll both endpoints on interval, exit non-zero on regression)
- [ ] M7: test suite green (fixtures incl. recorded responses)
- [ ] M8: README with examples, LICENSE, tag v1.0.0

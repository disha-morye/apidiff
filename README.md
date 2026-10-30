## Recorded responses (test fixtures)

The test suite uses inline mock objects to test the diffing and classification logic. Examples include:

- Status code changes (200 vs 404)
- JSON payload differences
- Header changes
- Status code changes

These are tested directly in the test files without external fixture files.
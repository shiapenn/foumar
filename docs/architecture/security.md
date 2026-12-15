# End-user security

Separating folders does not by itself protect a user. These controls do, and each has a task.

| Risk | Control | Task |
| --- | --- | --- |
| User data reaches Foumar | No server, no telemetry, no upload path | all |
| Reports committed by accident | `.foumar/` contains a `.gitignore` with `*` | T201 |
| Reports exposed by a public repository | No report in commits, artifacts, logs or PR text by default | T302 |
| Key leakage | Keys only from environment, Keychain or GitHub Secrets; redacted in errors; never in config or records | T101, Phase 2 |
| Secrets exposed to PR code | Stage 1 uses no secrets; never `pull_request_target`; third-party actions pinned by commit SHA | T302 |
| Prompt injection from web content | Fetched text is data; the step that reads it has no write token | T401, Phase 2 |
| Server-side request forgery | Fetch only the configured site; private addresses refused unless it is an explicitly configured local preview | T203, T204 |
| MCP tool reads or writes elsewhere | Paths resolved inside the project root | T301 |
| Malicious plugin | No auto-discovery; a plugin loads only when named | T101 |
| Private material published | Leak test on every PR: no `.foumar/`, `.env`, dataset files or key patterns tracked | T000 |

# Authenticity contract (enforced by the harness)

- Inaccessible platforms must be labeled `"Unverified"` and excluded from all metric denominators.
- Simulating AI platform search results is strictly prohibited.
- Standard search engine results cannot be reported as AI-generated citations.
- Crawl permission (`robots.txt` allow) cannot be equated with indexing, and live web search cannot be equated with model training data.
- An API answer with web search is reported as that **API surface** (e.g. `openai-responses-web-search`), never as what a user sees in the consumer app **[Q8]**.
- A provider whose terms do not permit storing or analysing its answers is `"Unverified"`, even when an API key is configured.
- `llms.txt` is reported as informational. Google states that Search, including AI Overviews and AI Mode, does not use it; Foumar must not claim otherwise or block a merge on its absence.
- Every report must log detection timestamp, region, language, and environment, separating verified facts from inferences and recommendations.

# ADR-0001: Separate public code, private assets and user data

**Status:** Accepted in intent (owner, Q1 and Q14); two-repository form proposed. **Date:** 2026-12-15.

**Decision.** Three zones: this repository (public-bound), a private repository for tuned algorithms, models and datasets, and the user's own project for their inputs and outputs. Two repositories because a public repository cannot hold private folders.

**Consequences.** This repository must work with the private one absent. Interfaces are public; implementations may not be. Nothing secret is ever committed here, since git history is hard to withdraw once public.

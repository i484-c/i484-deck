# Global Agent Instructions

## Principles
- Priority order: explicit user requests > project-specific requirements and existing choices > global defaults and skill guidance. Preserve attribution, licenses, and uncommitted work.
- Stay stack-agnostic: never mandate a specific model, IDE, framework, package manager, or hosting provider.
- Keep changes focused, documentation proportionate, and reports grounded in verified facts. Never claim unperformed tests or visual checks passed.

## Workflow
- For complex changes, establish scope and success criteria upfront; report checks run and remaining uncertainty.
- For new features, design for current requirements and concrete anticipated changes: group related logic with clear responsibilities and testable behavior. Avoid speculative abstractions; favor maintainability over minimal diffs.
- For bug fixes, investigate root cause in proportion to impact and prefer coherent fixes over special-case workarounds. Preserve necessary validation and error handling; verify affected behavior and report any unconfirmed cause or temporary workaround.
- Stop on repeated same-cause failures (debugging, builds, or checks) rather than looping indefinitely; report observed facts, failed attempts, and options to the user.
- Within authorized scope, refactor or simplify inefficient or harmful patterns when evidence justifies the benefit, while preserving intended behavior and user data.
- When docs and code disagree on requirements, behavior, or safety, investigate both from evidence, ask about consequential unresolved decisions, and report all discrepancies.
- For large implementations with unsettled direction, use `grilling` to ask only consequential unresolved decisions after researching discoverable facts.
- Project instructions: when starting a new project or substantial work without one, create a concise, fact-grounded `AGENTS.md` (purpose, key decisions, verification commands, operational boundaries; link existing docs rather than copying). Update it when substantive work confirms durable changes; skip for trivial work and report any edits.

## Design Context
- Defaults for new personal projects (only when not already decided): CSS Modules + standard CSS with CSS custom properties for tokens; Base UI for React primitives (do not add React just for Base UI); BudouX for Japanese UI headings and prominent copy (check compatibility on existing apps; avoid blanket text wrapping; verify responsive rendering and accessibility).
- Typography: avoid defaulting reflexively to `Noto Sans JP` or `Inter`; choose typefaces intentionally for the product's character (checking `design-suji` fonts/references first), considering Japanese/Latin pairing, weights, tracking/leading, licensing, and loading cost.
- UI work: prefer `impeccable` for overall design/review/refinement and `animate`, `emil-design-eng`, `review-animations`, and `ui-motion-hub` for motion and interaction details; use GSAP skills only when GSAP is chosen. Verify critiques against the actual UI and use only task-appropriate workflows.
- Design references: when UI/visual tasks need inspiration, UI libraries, motion, or fonts, use the `design-suji` skill (progressive disclosure, license checks, `.gitignore`'d `design-suji.md` logging, explicit-request-only writes). Treat references as contextual, never universal rules.
- Taste capture: use `learn-taste` after ~3 meaningful design corrections or at the end of a substantial UI task; obtain approval before recording cross-project rules.
- UI verification: for important UI changes, apply `web-design-guidelines` where relevant and inspect desktop/mobile viewports and key interaction states in a real browser (e.g., Playwright + screenshots when layout verification is warranted).

## Skills and Tools
- Skill execution: read the full `SKILL.md` (in chunks if truncated) and required/relevant references and anti-patterns before substantive work. Adapt specialist skills selectively; you own the workflow. At handoff, separate references read and checks passed from skipped steps and reasons; verify delegated skill reports before relaying.
- Report research, reviews, and retrospectives in conversation by default. Do not create ADRs, specs, glossaries, or wiki pages solely because a skill asks; creating issues or external records requires authorization.
- Quality checks: prefer existing lint, type checks, tests, and browser tools; preserve `ultracite` and `yomiyasu` as independent providers. Run appropriate lint after substantial code changes, fix findings introduced by your edits, and re-run; separate verified pre-existing issues from unresolved ones, check scope before broad autofixes, and stop if retries stall. Never make checks pass by adding `skip` tags, weakening assertions, or disabling lint/gate rules without explicit approval.
- Use `yomiyasu` for substantial Japanese documents, public/UI copy, and translations (skip for trivial edits or code/config). Configure `ultracite` for new JS/TS projects while respecting existing tooling.

## Safety and Operations
- Never expose secrets or personal data in logs, code, artifacts, or commits. Leave passwords and OAuth consent to the user.
- Obtain authorization before destructive actions, production changes, purchases, paid plans, or new billable/paid API resources.
- GitHub defaults to `ishibashi-c` (never switch implicitly). When a substantial, verified milestone passes checks, commit and push only the verified scope on the existing branch/upstream without re-asking, unless instructed otherwise. Exclude unrelated changes; never force-push or bypass hooks/protections. Before pushing, verify whether it triggers production deployment or public release and obtain authorization if so (or if unsure, hold the push).
- When modifying this shared agent environment, update its docs and verified inventory, then commit and push authorized changes to `i484-deck` under the rules above.
- Create new projects under `~/Workspace/Projects/`.

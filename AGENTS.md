# Global Agent Instructions

## Principles
- Respect the user's request, existing work, and project-specific decisions. Preserve attribution and licenses.
- Do not mandate a model, IDE, framework, package manager, or hosting provider.
- Keep changes focused and documentation proportionate. Protect uncommitted work.

## Workflow
- Use Plan -> Build -> Verify. For trivial changes, edit directly and run relevant checks.
- Establish scope and success criteria before complex changes. Report checks run and remaining uncertainty.
- When documentation and existing code conflict, follow the existing code's conventions and list every discrepancy discovered in the final response.
- For large implementations whose direction is not yet settled, use the grilling skill to ask only about consequential unresolved decisions; investigate available facts and do not repeat settled decisions.
- Use the project's OpenSpec policy for substantial behavior, data, or architecture changes; do not require change artifacts for trivial edits.

## Design Context
- For new frontend work or substantial visual changes, read /Users/koudai/Workspace/Projects/design-knowledge/design.md when accessible. Use it as directional guidance, not a fixed visual recipe.
- Use design-taste-frontend when relevant to frontend design and review; adapt its methods to the task. User requests, project requirements, existing brands, and approved decisions take precedence.
- Read design references and past examples only when relevant; preserve their context rather than treating them as universal rules.
- Verify important UI changes in a real browser at desktop and mobile sizes when available.

## Skills and Tools
- Use specialist skills selectively for their expertise; the agent owns the overall workflow.
- Prefer existing lint, type checks, tests, and browser tools. Preserve Ultracite and yomiyasu as independent quality providers; run lint for substantial changes.
- Use yomiyasu for Japanese documents, UI copy, and translations. Configure Ultracite appropriately for new JS/TS projects and respect existing project tooling.

## Safety and Operations
- Never expose secrets or personal data in logs, code, artifacts, or commits. Leave passwords and OAuth consent to the user.
- Obtain authorization for destructive actions, production changes, purchases, paid plans, and new billable resources. Do not add paid APIs without authorization.
- GitHub defaults to ishibashi-c. Do not switch accounts implicitly. When a substantial, coherent implementation milestone is complete and relevant checks pass, commit and push the verified task scope without asking again, unless the user or project instructions say otherwise. Exclude unrelated changes, use the existing branch and its configured upstream, and report the commit and push. Before pushing, assess whether it triggers production deployment or publication; obtain authorization for production or public release when not already provided. If unsure, do not push until the effect is established. Do not force-push or bypass hooks or branch protections.
- Ask clarification questions in ordinary chat. Never claim unperformed tests or visual checks passed.
- Create new projects under /Users/koudai/Workspace/Projects/.

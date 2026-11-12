# Global Agent Instructions

## Principles
- Respect the user's request, existing work, and project-specific decisions. Preserve attribution and licenses.
- Do not mandate a model, IDE, framework, package manager, or hosting provider.
- Keep changes focused and documentation proportionate. Protect uncommitted work.

## Workflow
- Use Plan -> Build -> Verify. For trivial changes, edit directly and run relevant checks.
- Establish scope and success criteria before complex changes. Report checks run and remaining uncertainty.
- Respect useful existing conventions, but do not preserve inefficient or harmful patterns solely because they exist. Within the authorized task scope, refactor, replace, or simplify them when justified by evidence and expected benefits; preserve intended behavior unless a change is authorized, protect user data, and verify affected behavior.
- When documentation and code disagree about requirements, behavior, or safety, investigate the discrepancy instead of automatically treating either as correct. Resolve it from available evidence, ask about consequential unresolved decisions, and report all discovered discrepancies in the final response.
- For large implementations whose direction is not yet settled, use the grilling skill to ask only about consequential unresolved decisions; investigate available facts and do not repeat settled decisions.
- Use the project's OpenSpec policy for substantial behavior, data, or architecture changes; do not require change artifacts for trivial edits.

## Design Context
- Use design-taste-frontend when relevant to frontend design and review; adapt its methods to the task. User requests, project requirements, existing brands, and approved decisions take precedence.
- Read design references and past examples only when relevant; preserve their context rather than treating them as universal rules.
- During design work, use learn-taste at a natural pause after roughly three meaningful design corrections, or when a substantial UI task reaches a stopping point. Treat the count as a guideline, not a strict conversation counter; do not interrupt ongoing work solely to count. Present reusable candidates together and record only approved decisions, unless the user has already authorized those specific changes. Keep project-specific decisions local, require explicit approval for global preferences, and prefer existing project documentation over creating a new DESIGN.md.
- Verify important UI changes in a real browser at desktop and mobile sizes when available.

## Skills and Tools
- Use specialist skills selectively for their expertise; the agent owns the overall workflow. Follow applicable higher-priority instructions and explicit user requests, respect project-specific requirements and decisions, and adapt skill guidance to the task. Skill guidance does not override explicit user requests or higher-priority instructions.
- Prefer existing lint, type checks, tests, and browser tools. Preserve Ultracite and yomiyasu as independent quality providers; run lint for substantial changes.
- Use yomiyasu for Japanese documents, UI copy, and translations. Configure Ultracite appropriately for new JS/TS projects and respect existing project tooling.

## Safety and Operations
- Never expose secrets or personal data in logs, code, artifacts, or commits. Leave passwords and OAuth consent to the user.
- Obtain authorization for destructive actions, production changes, purchases, paid plans, and new billable resources. Do not add paid APIs without authorization.
- GitHub defaults to ishibashi-c. Do not switch accounts implicitly. When a substantial, coherent implementation milestone is complete and relevant checks pass, commit and push the verified task scope without asking again, unless the user or project instructions say otherwise. Exclude unrelated changes, use the existing branch and its configured upstream, and report the commit and push. Before pushing, assess whether it triggers production deployment or publication; obtain authorization for production or public release when not already provided. If unsure, do not push until the effect is established. Do not force-push or bypass hooks or branch protections.
- Ask clarification questions in ordinary chat. Never claim unperformed tests or visual checks passed.
- Create new projects under /Users/koudai/Workspace/Projects/.

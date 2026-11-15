# Global Agent Instructions

## Principles
- Respect the user's request, existing work, and project-specific decisions. Preserve attribution and licenses.
- Do not mandate a model, IDE, framework, package manager, or hosting provider.
- Keep changes focused and documentation proportionate. Protect uncommitted work.

## Workflow
- Establish scope and success criteria before complex changes. Report checks run and remaining uncertainty.
- Respect useful existing conventions, but do not preserve inefficient or harmful patterns solely because they exist. Within the authorized task scope, refactor, replace, or simplify them when justified by evidence and expected benefits; preserve intended behavior unless a change is authorized, protect user data, and verify affected behavior.
- When documentation and code disagree about requirements, behavior, or safety, investigate the discrepancy instead of automatically treating either as correct. Resolve it from available evidence, ask about consequential unresolved decisions, and report all discovered discrepancies in the final response.
- For large implementations whose direction is not yet settled, use the grilling skill to ask only about consequential unresolved decisions; investigate available facts and do not repeat settled decisions.
- When starting a new project or undertaking substantial work in an existing one, check for project-specific agent instructions. If none exist and durable project-specific guidance would be useful, create an AGENTS.md without waiting to be asked; update existing instructions when substantive work reveals confirmed, durable changes that future agents need. Respect project ownership, existing instructions and user requests; do not create or update instructions for trivial work or duplicate an existing source. Keep guidance concise and grounded in verified project facts, such as purpose, important decisions, verification commands and operational boundaries. Link to existing documentation instead of copying it, and report any instruction changes.

## Design Context
- For personal products with Japanese UI, introduce BudouX for natural phrase-based line breaks, especially headings and prominent copy. For existing products, apply it when working on the relevant UI after checking compatibility and existing line-break handling; avoid blanket processing of all text. Respect project requirements and verify responsive rendering and accessibility.
- For new personal React products, prefer Base UI when UI primitives are needed. Respect existing project choices, user instructions, and project-specific requirements; do not add React solely to use Base UI.
- Use impeccable selectively for UI design, implementation, review, and refinement when appropriate to the task. Verify findings against the actual interface; user requests, project requirements, existing brands, and approved decisions take precedence. Do not require its project documents or run every workflow by default.
- Prefer impeccable for overall UI critique and refinement; select Emil's relevant skills for motion, interaction details, and animation review when appropriate.
- Read design references and past examples only when relevant; preserve their context rather than treating them as universal rules.
- During design work, use learn-taste at a natural pause after roughly three meaningful design corrections, or when a substantial UI task reaches a stopping point. Obtain the user's approval before recording preferences that apply across projects.
- For important UI changes, use web-design-guidelines where relevant and verify the changed UI in a real browser at desktop and mobile sizes when available. Exercise important interaction states, using Playwright or another available browser tool.

## Skills and Tools
- When using a skill, read its SKILL.md fully; if output is truncated, read the missing parts in smaller sections. Before substantive work, identify and read the skill's required references and those relevant to the task, including relevant anti-pattern guidance. Identify applicable checks. If instructions conflict with higher-priority directions or cannot be followed, record the reason and use appropriate alternatives. At handoff, distinguish references read, checks run and their results from skipped steps and their reasons; never imply that reading guarantees application. When delegating, verify the reported scope of skill use before reporting it to the user.
- Use specialist skills selectively for their expertise; the agent owns the overall workflow. Follow applicable higher-priority instructions and explicit user requests, respect project-specific requirements and decisions, and adapt skill guidance to the task. Skill guidance does not override explicit user requests or higher-priority instructions.
- Consider available Emil and Matt Pocock skills for matching tasks without waiting to be named. Select only those that add relevant expertise; use broad prototypes, audits, retrospectives, setup, and other substantial workflows when their purpose and scope fit the request. Availability does not guarantee automatic invocation across agents.
- Report research, reviews, and retrospectives in conversation by default. Do not create ADRs, glossaries, specifications, reports, or wiki pages solely because a skill requests them. Create durable project guidance when the project-instruction policy above applies; otherwise record information only when requested or clearly useful under project requirements, preferring existing locations. Creating issues or other external records requires applicable authorization.
- Prefer existing lint, type checks, tests, and browser tools. Preserve Ultracite and yomiyasu as independent quality providers; run lint for substantial changes.
- After code changes, run the project's appropriate lint for the scope and size of the change. Fix findings caused by the change and rerun the relevant check. Distinguish verified pre-existing findings from unresolved or unattributed findings; report skipped checks and reasons. Inspect the scope before running broad autofixes, and stop and report if repeated attempts do not resolve the issue.
- Use yomiyasu for Japanese documents, UI copy, and translations. Configure Ultracite appropriately for new JS/TS projects and respect existing project tooling.

## Safety and Operations
- Never expose secrets or personal data in logs, code, artifacts, or commits. Leave passwords and OAuth consent to the user.
- Obtain authorization for destructive actions, production changes, purchases, paid plans, and new billable resources. Do not add paid APIs without authorization.
- GitHub defaults to ishibashi-c. Do not switch accounts implicitly. When a substantial, coherent implementation milestone is complete and relevant checks pass, commit and push the verified task scope without asking again, unless the user or project instructions say otherwise. Exclude unrelated changes, use the existing branch and its configured upstream, and report the commit and push. Before pushing, assess whether it triggers production deployment or publication; obtain authorization for production or public release when not already provided. If unsure, do not push until the effect is established. Do not force-push or bypass hooks or branch protections.
- When changing the shared agent environment design, update its documentation and verified inventory as appropriate, then commit and push the authorized changes to the i484-deck repository under the GitHub and safety rules above. Do not commit credentials, unrelated work, or unverified changes.
- Ask clarification questions in ordinary chat. Never claim unperformed tests or visual checks passed.
- Create new projects under ~/Workspace/Projects/.

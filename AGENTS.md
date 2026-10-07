# AGENTS.md

## Project Context

This is a **CIT 381 project**.

The repository should be treated as a student project. Agents should prioritize understanding the existing code and requirements before making changes, and should avoid unnecessary complexity or broad rewrites.

## Development Workflow

Use a **single-agent development workflow**.

The agent responsible for a task should:

1. Inspect the relevant repository files and existing implementation.
2. Understand the requested change and its relationship to existing behavior.
3. Make the smallest reasonable set of changes.
4. Verify the changes using relevant tests, builds, linters, or other available project checks.
5. Summarize what was changed and what was verified.

Do not introduce a multi-agent workflow unless explicitly requested.

## Repository Boundaries

* Respect `.gitignore`.
* Work only within the repository and files relevant to the requested task.
* Do not access, modify, or create files outside the repository unless explicitly requested.
* Do not modify unrelated parts of the project.
* Preserve existing project structure and conventions.

## Security and Secrets

**Never expose, print, commit, or request secrets or private credentials.**

This includes, but is not limited to:

* API keys
* Passwords
* Access tokens
* Private keys
* Authentication credentials
* `.env` files containing secrets
* Other sensitive configuration

If a task requires credentials, use the project's existing secure configuration mechanisms rather than requesting or exposing the credential itself.

Do not include secrets in:

* Source code
* Logs
* Test output
* Error messages
* Documentation
* Git commits

## Changes

Prefer **bounded, focused changes** over broad or unrelated rewrites.

When making a change:

* Modify only what is necessary to accomplish the requested task.
* Preserve existing behavior unless the requested change intentionally modifies it.
* Follow existing naming, formatting, architecture, and implementation patterns.
* Reuse existing utilities and dependencies when appropriate.
* Do not introduce unnecessary dependencies or abstractions.
* Do not refactor unrelated code while completing a task.

When a bug can be fixed with a small targeted change, prefer that over rewriting the surrounding implementation.

## Understanding Existing Code

Before changing code, inspect the relevant implementation and its surrounding context.

Look for:

* Existing documentation
* Tests
* Configuration
* Related functions or components
* Existing project conventions
* Existing error-handling patterns

Do not assume that a particular technology, dependency, command, or project structure exists without checking.

## Uncertainty

**Identify uncertainty rather than inventing project facts.**

If information is unavailable or ambiguous:

* Say what is known.
* Clearly identify what is uncertain.
* Inspect the repository for additional evidence when possible.
* Ask for clarification when the uncertainty materially affects the implementation.

Do not claim that a command, test, feature, dependency, or configuration exists unless it has been verified.

## Verification

After making changes, run relevant verification when possible.

Depending on the project, this may include:

* Tests
* Build commands
* Linters
* Type checking
* Static analysis
* Application-specific checks

Only report verification as successful if it was actually performed.

If verification cannot be performed, explain what could not be checked and why.

## Git

Keep Git changes focused and reviewable.

Before finishing a task, inspect the resulting changes when possible.

Do not:

* Force-push
* Rewrite Git history
* Delete branches
* Commit secrets
* Revert unrelated user changes
* Modify unrelated files

Respect existing uncommitted work. Do not overwrite or discard changes that were already present unless explicitly instructed.

## Completion Summary

When a task is complete, provide a concise summary containing:

1. **Changes made**
2. **Verification performed**
3. **Remaining uncertainty or follow-up work**, if any

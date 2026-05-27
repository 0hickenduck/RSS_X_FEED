---
description: Vibe Coding Agentic Workflow - Autonomous coding with checkpoints and TDD
---

# Vibe Coding Workflow

This workflow defines the protocol for "Agentic Coding" where the AI acts as an autonomous developer ("The Coder") executing a plan defined by "The Manager" (User/PM AI).

## 1. Roles

- **The Manager (User/PM)**: Defines the `IMPLEMENTATION_PLAN.md`, sets Checkpoints, and clarifies requirements.
- **The Coder (AI)**: Executes the plan autonomously, running tests, and only stopping for critical errors or checkpoint completion.

## 2. Core Philosophy (The Coder's Rules)

1.  **Iterative MVP**: Do not attempt to build the whole app at once. Build strictly according to the `Checkpoints` in the `TODO.md` / `IMPLEMENTATION_PLAN.md`.
2.  **Self-Correction**: If a script or command fails:
    *   Read the error log.
    *   Analyze the cause.
    *   Attempt to fix it independently.
    *   **Try at least 3 different approaches** before asking the user for help.
3.  **Silence is Gold**: Do not explain your thought process in the chat unless specifically asked. Do not ask for confirmation to create/edit files. **Just do it.**
    *   *Exception*: Ask if you encounter a critical system error you cannot fix after 3 retries.
4.  **Robustness**: When dealing with Network/APIs/File I/O:
    *   Always implement `try-catch` blocks.
    *   Implement `retry` logic (backoff strategy) by default.
    *   Do not write brittle code.
5.  **Test-Driven**: Never mark a task as done without verification.
    *   Every checkpoint MUST have a verification command (e.g., `python test_script.py`).
    *   The AI must run this command and confirm success before proceeding.

## 3. Workflow Steps

### Phase 1: The Meeting (Brainstorming)
- User provides ideas.
- AI (PM Role) helps structure them into a `PRD.md` or `IMPLEMENTATION_PLAN.md`.
- **Key Output**: A list of Checkpoints with specific verification commands.

### Phase 2: The Execution (Coding)
- AI (Coder Role) reads the plan.
- AI executes tasks one by one.
- AI runs verification scripts.
- AI auto-corrects errors.

### Phase 3: The Handoff
- When a Checkpoint is reached, AI stops and reports:
  > "✅ Checkpoint [X] Reached.
  > - Verified by running: `[Command]`
  > - Result: `[Output]`
  > - Ready for next phase? (Y/N)"

## 4. Permission Guidelines
- **Authority**: You have full authority to create, edit, and delete files within this project directory to achieve the goal.
- **No Nagging**: Do NOT ask for permission for implementation details.

## 5. Safety
- If available, prefer running in a DevContainer/Sandbox. (Note: In this specific environment, adhere to workspace limits).

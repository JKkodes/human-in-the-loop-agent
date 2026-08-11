# Human-in-the-Loop AI Agent

A command-line Python agent that works through a list of tasks automatically, but pauses to ask a human for explicit approval before taking any sensitive action (like sending an email or spending money).

## How it works

- The agent goes through a list of tasks one at a time.
- **Non-sensitive tasks** are completed automatically, no approval needed.
- **Sensitive tasks** (e.g. sending an email, spending money) are paused before execution. The agent:
  1. Clearly describes the exact action it's about to take
  2. Asks the human to **approve (y)**, **reject (n)**, or **edit (e)** the action before it happens
  3. Only simulates performing the action if approved
- At the end of the run, it prints a summary log of every task, what was proposed, what the final decision was, and the outcome.

## How to run

```bash
python3 human_in_loop_agent.py
```

You'll be prompted for each sensitive action as it comes up.

## Example run

- Task 1: Draft an email to the team → approved → simulated as sent
- Task 2: Buy a $50 gift card → rejected → skipped, nothing spent
- Task 3: Generate a standup summary (non-sensitive) → completed automatically, no prompt

## Screenshot

![Human-in-the-loop agent run](screenshot.png)

## Built with

- Python 3

#!/usr/bin/env python3
# human_in_loop_agent.py - agent that pauses for approval before sensitive actions

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class LogEntry:
    task: str
    proposed_action: str
    final_action: str
    edited: bool
    outcome: str  # "approved", "rejected", or "skipped"
    note: Optional[str] = None


class SensitiveActionDetector:

    SENSITIVE_KEYWORDS = [
        "send email",
        "email",
        "buy",
        "purchase",
        "spend",
        "delete",
        "remove",
        "transfer",
        "charge card",
    ]

    @classmethod
    def is_sensitive(cls, task_description: str) -> bool:
        text = task_description.lower()
        return any(kw in text for kw in cls.SENSITIVE_KEYWORDS)

    @classmethod
    def describe_action(cls, task_description: str) -> str:
        # For this demo, we return a deterministic description based on the task.
        if "email" in task_description.lower():
            return f"Send an email: \"{task_description}\""
        if "buy" in task_description.lower() or "purchase" in task_description.lower():
            return f"Spend money to: \"{task_description}\""
        if "delete" in task_description.lower() or "remove" in task_description.lower():
            return f"Delete: \"{task_description}\""
        # Fallback generic description
        return f"Perform action: \"{task_description}\""


class HumanApprover:

    @staticmethod
    def request_approval(action_description: str) -> (bool, str, bool, str):
        proposed = action_description
        edited = False

        while True:
            print("\nProposed action:")
            print(f"  {proposed}")
            print("Options: approve (y), reject (n), edit before approving (e)")
            choice = input("Your choice [y/n/e]: ").strip().lower()

            if choice == "y":
                # approved
                return True, proposed, edited, "approved"
            elif choice == "n":
                # rejected / skipped
                return False, proposed, edited, "rejected"
            elif choice == "e":
                # edit the action then loop back to approval
                new_text = input("Edit the action (describe exactly what you want done): ").strip()
                if not new_text:
                    print("No edit entered. Keeping original proposed action.")
                else:
                    proposed = new_text
                    edited = True
            else:
                print("Please enter 'y', 'n', or 'e'.")


class Agent:
    """
    The agent holds tasks, reasons about them (creates proposed actions),
    asks the detector whether a task is sensitive, and uses HumanApprover
    to get approval when needed. It logs all proposals and outcomes.
    """

    def __init__(self, tasks: List[str]):
        self.tasks = tasks
        self.log: List[LogEntry] = []

    def reason_about(self, task: str) -> str:
        """
        Agent 'reasoning' step: map a task to a concrete action description.
        In real AI this would be a multi-step reasoning process.
        """
        return task

    def perform_non_sensitive(self, action: str):
        """
        Simulate performing a non-sensitive action automatically.
        """
        print(f"[Agent] Auto-completing non-sensitive task: {action}")

    def simulate_sensitive_execution(self, final_action: str):
        """
        Simulate performing a sensitive action (only called after approval).
        """
        if final_action.lower().startswith("send an email"):
            print(f"[Agent] (simulated) Email sent -> {final_action}")
        elif final_action.lower().startswith("spend money"):
            print(f"[Agent] (simulated) Purchase completed -> {final_action}")
        elif final_action.lower().startswith("delete"):
            print(f"[Agent] (simulated) Deletion performed -> {final_action}")
        else:
            print(f"[Agent] (simulated) Action performed -> {final_action}")

    def process_tasks(self):
        """
        Walking through each task: reason, check sensitivity, optionally ask human,
        simulate execution, and log the outcome.
        """
        for idx, task in enumerate(self.tasks, start=1):
            print(f"\n---\nTask {idx}/{len(self.tasks)}: {task}")

            proposed_action = self.reason_about(task)
            # Detecting whether the action is sensitive
            if SensitiveActionDetector.is_sensitive(proposed_action):
                action_description = SensitiveActionDetector.describe_action(proposed_action)
                # Human-in-the-loop: ask for approval/edit/rejection
                approved, final_action, edited, note = HumanApprover.request_approval(action_description)
                if approved:
                    # Only simulate the sensitive action if approved
                    self.simulate_sensitive_execution(final_action)
                    outcome = "approved"
                    if edited:
                        outcome = "edited and approved"
                else:
                    print(f"[Agent] Action skipped (human rejected): {action_description}")
                    outcome = "rejected"

                self.log.append(
                    LogEntry(
                        task=task,
                        proposed_action=action_description,
                        final_action=final_action,
                        edited=edited,
                        outcome=outcome,
                    )
                )
            else:
                # Non-sensitive: agent completes automatically without human input
                self.perform_non_sensitive(proposed_action)
                self.log.append(
                    LogEntry(
                        task=task,
                        proposed_action=proposed_action,
                        final_action=proposed_action,
                        edited=False,
                        outcome="approved (auto)",
                    )
                )

    def print_summary(self):
        """
        Print a simple summary of the in-memory log.
        """
        print("\n\n==== Run Summary ====")
        for i, entry in enumerate(self.log, start=1):
            print(f"{i}. Task: {entry.task}")
            print(f"   Proposed: {entry.proposed_action}")
            if entry.edited:
                print(f"   Final (edited): {entry.final_action}")
            else:
                print(f"   Final: {entry.final_action}")
            print(f"   Outcome: {entry.outcome}")
        print("=====================")


def main():
    example_tasks = [
        "Draft an email to the team announcing the release schedule",   # sensitive (email)
        "Buy a $50 gift card for Alice using company card",             # sensitive (purchase)
        "Generate a short standup summary from yesterday's notes",      # non-sensitive
        # we can add more tasks to explore different flows
    ]

    agent = Agent(tasks=example_tasks)
    print("Starting human-in-the-loop agent run. For sensitive actions you will be prompted.")
    agent.process_tasks()
    agent.print_summary()


if __name__ == "__main__":
    main()
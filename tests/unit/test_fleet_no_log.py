# Copyright: (c) 2024-2026, Arillso
# MIT License (see LICENSE or https://opensource.org/licenses/MIT)

"""Guards the secret masking of the fleet role's loops.

Ansible hands the loop item to every callback, on failure as well as on
success, no matter which of its fields the module reads. A task that loops
over GitRepo entries or over retrieved Secrets therefore exposes their
credentials unless the task itself sets `no_log`.

Parsing is line-based for the reason given in test_helm_per_host.py.
"""

import re
from pathlib import Path

TASKS_DIR = Path(__file__).resolve().parent.parent.parent / "roles" / "fleet" / "tasks"

# Loop sources whose items carry credentials: the GitRepo entries, the
# registered results that repeat them, and the retrieved token Secrets.
SECRET_LOOP = re.compile(
    r"^  loop:.*\b(fleet_gitrepos|fleet_gitrepo_results|fleet_registration_token_secrets)\b",
    re.MULTILINE,
)
NO_LOG = re.compile(r"^  no_log: true$", re.MULTILINE)


def secret_loop_tasks():
    """(file, task text) for every task looping over credential-bearing items."""
    return [
        (path.name, task)
        for path in sorted(TASKS_DIR.glob("*.yml"))
        for task in re.split(r"^- name: ", path.read_text(), flags=re.MULTILINE)[1:]
        if SECRET_LOOP.search(task)
    ]


def test_loops_over_credentials_set_no_log():
    tasks = secret_loop_tasks()
    assert tasks, "no credential loop found; the pattern no longer matches the role"
    offenders = [
        f"{name}: {task.splitlines()[0]}" for name, task in tasks if not NO_LOG.search(task)
    ]
    assert not offenders, f"loops over credentials without no_log: {offenders}"

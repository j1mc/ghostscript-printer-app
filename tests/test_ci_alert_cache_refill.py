"""A failed BuildStream cache refill on main must open an alert issue."""

from __future__ import annotations

import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    path = ROOT / ".github/workflows" / name
    return yaml.load(path.read_text(), Loader=yaml.BaseLoader)


class CacheRefillAlertTests(unittest.TestCase):
    def test_refill_is_watched(self):
        alert = load("ci-alert.yml")
        refill_name = load("bst-cache.yml")["name"]
        self.assertIn(refill_name, alert["on"]["workflow_run"]["workflows"])
        self.assertIn("cache-refill-alert", alert["jobs"])
        condition = alert["jobs"]["cache-refill-alert"]["if"]
        self.assertIn(f"workflow_run.name == '{refill_name}'", condition)
        self.assertIn("workflow_run.head_branch == 'main'", condition)
        self.assertIn("workflow_run.conclusion == 'failure'", condition)
        self.assertIn("workflow_run.conclusion == 'timed_out'", condition)
        self.assertIn("workflow_run.conclusion == 'success'", condition)

    def test_publish_alert_ignores_refill_runs(self):
        alert = load("ci-alert.yml")
        publish_name = load("registry-actions.yml")["name"]
        condition = alert["jobs"]["alert"]["if"]
        self.assertIn(f"workflow_run.name == '{publish_name}'", condition)

    def test_concurrency_is_scoped_per_workflow(self):
        group = load("ci-alert.yml")["concurrency"]["group"]
        self.assertIn("github.event.workflow_run.name", group)


if __name__ == "__main__":
    unittest.main()

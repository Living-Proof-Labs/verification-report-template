# SPDX-License-Identifier: Apache-2.0
"""Verify two offline review revisions against the template's saved mock run."""

import argparse
import json
import shutil
from hashlib import sha256
from pathlib import Path

from livingproof_evaluator_mcp.review_publication import prepare
from livingproof_evaluator_mcp.submit_review import WORKFLOW, receive
from livingproof_results import run_ids, verify_run

REPO = "Example/verification-template"
ORIGINAL = ".github/workflows/verify-and-report.yml"
SITE_PREFIX = "template-review-site-"


def files(folder):
    return {
        p.relative_to(folder): sha256(p.read_bytes()).hexdigest()
        for p in folder.rglob("*")
        if p.is_file()
    }


def receipt(folder, previous, run_id, revision, client, verdict):
    folder.mkdir(parents=True)
    manifest = previous / "run.json"
    payload = {
        "run_id": run_id,
        "run_sha256": sha256(manifest.read_bytes()).hexdigest(),
        "request_id": f"offline-template-review-r{revision}",
        "verdict": verdict,
        "rationale": f"Offline template test, revision {revision}; not a robot finding.",
        "assisting_client": client,
    }
    context = {
        "GITHUB_REPOSITORY": REPO,
        "GITHUB_EVENT_NAME": "workflow_dispatch",
        "GITHUB_RUN_ATTEMPT": "1",
        "GITHUB_REF": "refs/heads/main",
        "GITHUB_WORKFLOW_REF": f"{REPO}/{WORKFLOW}@refs/heads/main",
        "GITHUB_RUN_ID": str(20 + revision),
        "GITHUB_ACTOR": "template-fixture",
        "GITHUB_TRIGGERING_ACTOR": "template-fixture",
        "GITHUB_ACTOR_ID": "123",
    }
    assert receive(context, {"inputs": {**payload, "dry_run": "false"}}, folder)


class LocalArtifacts:
    # Model GitHub transport only; run the real successor and rendering code.
    repo = REPO

    def __init__(self, run_id, source):
        self.items = []
        self.paths = {}
        self.add(f"livingproof-results-{run_id}-r1", source, 11)

    def add(self, name, source, workflow_run):
        artifact_id = len(self.items) + 1
        self.paths[artifact_id] = source
        self.items.append(
            {
                "id": artifact_id,
                "name": name,
                "workflow_run": {"id": workflow_run},
                "expired": False,
            }
        )

    def artifacts(self, name=None):
        return [item for item in self.items if name is None or item["name"] == name]

    def trusted(self, run, workflow):
        return workflow == (ORIGINAL if run == 11 else WORKFLOW)

    def fetch(self, item, target):
        shutil.copytree(self.paths[item["id"]], target)


def check(source, work):
    (run_id,) = run_ids(source)
    original = source / "runs" / run_id
    before = files(original)
    grade = verify_run(original).manifest["verdict"]
    assert grade == "PASS", "The template mock run must pass before reviews"
    previous = original
    public_root = "https://example.invalid/template/reviews"
    store = LocalArtifacts(run_id, source)
    for revision, client, verdict in [(2, "dot", "FAIL"), (3, "antigravity", "PASS")]:
        prior = files(previous)
        incoming = work / f"receipt-r{revision}"
        receipt(incoming, previous, run_id, revision, client, verdict)
        staged = work / f"revision-{revision}"
        name = prepare(
            store,
            incoming,
            staged,
            public_root,
            original_workflow=ORIGINAL,
            site_prefix=SITE_PREFIX,
        )
        assert name == f"{run_id}-r{revision}"
        report = staged / "site" / run_id
        successor = staged / "results" / "runs" / run_id
        manifest = verify_run(successor).manifest
        assert manifest["revision"] == revision and manifest["id"] == run_id
        assert manifest["verdict"] == grade
        assert files(original) == before and files(previous) == prior
        assert (
            prior.items() - {(Path("run.json"), prior[Path("run.json")])}
            <= files(successor).items()
        )
        assert (report / "runs" / run_id / "run.json").read_bytes() == (
            successor / "run.json"
        ).read_bytes()
        summary = json.loads((report / "index.json").read_bytes())["runs"]
        assert [row["id"] for row in summary] == [run_id] and summary[0][
            "verdict"
        ] == grade
        offer = json.loads(
            (successor / "evaluators/ai-agent/output/offer.json").read_bytes()
        )
        assert offer["run_url"] == f"{public_root}/{run_id}/run/{run_id}/"
        static = (report / "run" / run_id / "index.html").read_text(encoding="utf-8")
        assert "template-fixture + Dot" in static
        if revision == 3:
            assert "template-fixture + Antigravity Remote" in static
        store.add(f"livingproof-results-{name}", staged / "results", 20 + revision)
        store.add(f"{SITE_PREFIX}{name}", staged / "site", 20 + revision)
        previous = successor
        print(
            f"Verified {run_id} r{revision}, {revision - 1} offline review(s), original grade {grade}."
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    check(args.source, args.output)

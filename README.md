# Verification report template

Build robots? Run a simulation test for your robot, then see what happened in a report from your own GitHub repo.

## Get your first report

1. Click **Use this template** to create a repo.
2. Go to **Actions → Verify and report → Run workflow**.
3. Download the `livingproof-report-<run>-<attempt>` artifact, unzip it, and serve the folder with a local web server. The review-ready history, with the AI Agent review offer, is published to GitHub Pages (see below). The original results are in the `livingproof-results-<run-id>-r1` artifact.

To publish online, set **Settings → Pages → Source** to **GitHub Actions**, then push to `main` (edit `push.branches` in the workflow if your default branch has another name). To publish from a manual run, select **Publish the report to GitHub Pages**. The deployment job links to the report. History uses the latest 20 retained saves from your default branch, including runs saved without publishing. Every pull request (and merge group, if enabled) runs verification; those results are downloadable from their Actions run, do not enter History, and do not deploy to Pages.

GitHub Pages is the default publishing target. If your report site approaches the GitHub Pages size limit of about 1 GB, set the repository variable `REPORT_DEPLOY_TARGET` to `external`. The workflow then skips the Pages deployment and uploads the assembled site as `livingproof-static-site-<run_id>-<run_attempt>` for your own deploy job. A manual run can override this with the optional `report_deploy_target` input. See [External static hosting](https://docs.livingprooflabs.com/external-static-hosting.html).

## The short version

The [workflow](.github/workflows/verify-and-report.yml) checks out the repo, verifies, saves the results, reports, and prepares a review-ready history with an AI Agent review offer on every run. It is the same file in every repo. The default robot, scenario and world are set in one config, [`.github/livingproof/verify.json`](.github/livingproof/verify.json):

```json
{
  "format": "livingproof-verifier-config/2.0.0",
  "trial": {
    "robot": "unitree-g1@5.3.1",
    "sim": "mujoco@9.3.21",
    "configuration": "playground",
    "scenario": "walk-hallway@0.3.0",
    "world": { "id": "hallway-open", "version": "0.9.0" }
  },
  "evaluators": [
    { "package": "livingproof-evaluator-run", "version": "3.2.1" },
    { "package": "livingproof-evaluator-scenario", "version": "2.6.1" }
  ]
}
```

The config names the robot, simulator, scenario, world and evaluators by `id@version`. By default, they come from the pinned Living Proof image (`RUNTIME` in the workflow), so you don't need copies of profiles, worlds or descriptors in your repo. The robot, simulator and evaluator versions must be the exact package versions installed in the image. The scenario revision and world version must be ones the image's installed catalogs ship or ones supplied by your own files (see [Add private scenarios and worlds](#add-private-scenarios-and-worlds)). If any of them is not, the verifier stops before it runs anything and writes no run. When you move `RUNTIME` to a new image, update the versions in the config to match it.

There is no `trial.name`, so the verifier names the trial from its scenario, configuration profile, robot id and simulator id, with no versions: `walk-hallway-playground-unitree-g1-mujoco`. That name is the report history key, so it stays the same when you move to new package versions. Set `trial.name` only if you want a different name; changing it starts a new history.

The example runs the [walk-hallway](https://github.com/Living-Proof-Labs/robot-capability-specs/tree/v6.0.1/specs/scenarios/walk-hallway) scenario, revision 0.3.0, with a Unitree G1 in MuJoCo in the open hallway world. The scenario sets the command and the time limit, and the report shows each step's verdict with a video of the trial.

To try a mock robot and simulator instead, replace the config with:

```json
{
  "format": "livingproof-verifier-config/2.0.0",
  "trial": { "name": "mock", "robot": "mock@4.1.1", "sim": "mock@5.1.20" },
  "evaluators": [
    { "package": "livingproof-evaluator", "version": "4.4.9", "id": "mock-evaluator-pass" }
  ]
}
```

## Review a run with an AI assistant

The published report offers a review prompt. Open the report on GitHub Pages, select a run, and open the **AI Agent** tab. Copy the review prompt into your AI assistant. The prompt names that run's HTTPS URL on your report site; the link is resolved from the page you opened, so the workflows do not hardcode a report URL.

The assistant helps you inspect the run and drafts a verdict (`PASS`, `FAIL`, or `ADVISORY`) with a rationale. Nothing is saved until you approve it. An approved review is submitted by dispatching [Receive a human evaluation](.github/workflows/submit-review.yml) on your default branch, from a GitHub account that can run workflows in the repo, with the inputs the prompt lists (`run_id`, `run_sha256`, `request_id`, `verdict`, `rationale`, and optionally `dry_run`, `assisting_client`, and `review_bundle`). Set `dry_run` to validate a review without saving it.

A saved review becomes a new stacked revision of that run. When **Receive a human evaluation** finishes successfully on the default branch, **Verify and report** runs again and republishes the report to GitHub Pages, so the stacked revision appears in the published history. Earlier revisions stay saved.

## Add private scenarios and worlds

To run your own scenario and world beside the default one, commit them as JSON files and add `.github/livingproof/verify-private.json`, which lists them under `catalog` and names them in `trial`. The workflow's private catalog steps run only when that file exists, and both runs appear in one report. See the [Burger example](https://docs.livingprooflabs.com/example-robotis-burger/index.html#run=01a2d500-bab6-77b1-91fe-64e024f754d3) for a working private scenario and world.

## Bring your own robot

1. Implement the [robot interface](https://github.com/Living-Proof-Labs/livingproof-robot/blob/v1.4.2/README.md). See [how G1 implements it](https://github.com/Living-Proof-Labs/livingproof-unitree-g1/blob/v2.10.0/src/lpl_g1/robot.py).
2. Choose a [simulator provider](https://github.com/Living-Proof-Labs/livingproof-sim/blob/v1.5.0/README.md) and include both packages in your pinned runtime image.
3. Name them in `.github/livingproof/verify.json` as `id@version`.

## Releases

The [release workflow](.github/workflows/release.yml) uses Living Proof’s Release Action and Conventional Commits to publish GitHub releases from protected `main`. Protect `main` in your new repo to enable releases. Set the `RELEASES_ENABLED` repository variable to `false` to skip publishing. No custom secret is needed.

Dependency pins are updated manually after release qualification. Renovate is disabled in this template.

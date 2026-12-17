# Verification report template

Build robots? Run a simulation test for your robot, then see what happened in a report from your own GitHub repo.

## Get your first report

1. Click **Use this template** to create a repo.
2. To publish a report, protect `main` and set **Settings → Pages → Source** to **GitHub Actions** once.
3. Go to **Actions → Verify and report → Run workflow**, choose `main`, and select **Publish the report and recent main History on GitHub Pages**. Open the URL on the **Deploy report** job.

Publishing is opt-in. Report Action uses this workflow’s default History: up to 20 recent saved runs on `main`, including runs saved without publishing. Pull requests preview their own run and never enter public History. Pages serves the assembled report. History uses retained GitHub Actions artifacts, so expired results are no longer collected. To view one locally, download `livingproof-report-<run>-<attempt>`, unzip it, and serve the folder with a local web server. The original results are in `livingproof-results-<run-id>-r1`.

## The short version

The [workflow](.github/workflows/verify-and-report.yml) has four steps: check out the repo, verify, save the results, and report. An optional GitHub Pages deploy serves the report without rerunning verification. Everything specific to your robot is in one config, [`.github/livingproof/verify.json`](.github/livingproof/verify.json):

```json
{
  "format": "livingproof-verifier-config/2.0.0",
  "trial": {
    "name": "g1-mujoco",
    "robot": "unitree-g1@5.0.12",
    "sim": "mujoco@9.3.7",
    "configuration": "playground",
    "scenario": "walk-hallway@0.2.0",
    "world": { "id": "hallway-open", "version": "0.2.0" }
  },
  "evaluators": [
    { "package": "livingproof-evaluator-run", "version": "3.1.9" },
    { "package": "livingproof-evaluator-scenario", "version": "2.2.5" }
  ]
}
```

The config only names things by `id@version`: the robot, the simulator, the scenario, the world and the evaluators. The packages come from the pinned Living Proof image (`RUNTIME` in the workflow), so there are no copies of profiles, worlds or descriptors in your repo. Each version must match what is installed in the image, and the verifier stops before it runs anything if one does not.

The example runs the [walk-hallway](https://github.com/Living-Proof-Labs/robot-capability-specs/tree/v5.0.0/specs/scenarios/walk-hallway) scenario, revision 0.2.0, with a Unitree G1 in MuJoCo in the open hallway world. The scenario sets the command and the time limit, and the report shows each step's verdict with a video of the trial.

To try a mock robot and simulator instead, replace the config with:

```json
{
  "format": "livingproof-verifier-config/2.0.0",
  "trial": { "name": "mock", "robot": "mock@4.0.11", "sim": "mock@5.1.11" },
  "evaluators": [
    { "package": "livingproof-evaluator", "version": "4.3.17", "id": "mock-evaluator-pass" }
  ]
}
```

## Bring your own robot

1. Implement the [robot interface](https://github.com/Living-Proof-Labs/livingproof-robot/blob/v1.4.2/README.md). See [how G1 implements it](https://github.com/Living-Proof-Labs/livingproof-unitree-g1/blob/v2.10.0/src/lpl_g1/robot.py).
2. Choose a [simulator provider](https://github.com/Living-Proof-Labs/livingproof-sim/blob/v1.5.0/README.md) and include both packages in your pinned runtime image.
3. Name them in `.github/livingproof/verify.json` as `id@version`.

## Releases

The [release workflow](.github/workflows/release.yml) uses Living Proof’s Release Action and Conventional Commits to publish GitHub releases from protected `main`. Protect `main` in your new repo to enable releases. Set the `RELEASES_ENABLED` repository variable to `false` to skip publishing. No custom secret is needed.

Dependency pins are updated manually after release qualification. Renovate is disabled in this template.

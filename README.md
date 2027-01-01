# Verification report template

Build robots? Run a simulation test for your robot, then see what happened in a report from your own GitHub repo.

## Get your first report

1. Click **Use this template** to create a repo.
2. Go to **Actions → Verify and report → Run workflow**.
3. Download the `livingproof-report-<run>-<attempt>` artifact, unzip it, and serve the folder with a local web server. The review-ready history, with the AI Agent review offer, is published to GitHub Pages (see below). The original results are in the `livingproof-results-<run-id>-r1` artifact.

To publish online, set **Settings → Pages → Source** to **GitHub Actions**, then push to `main` (edit `push.branches` in the workflow if your default branch has another name). To publish from a manual run, select **Publish the report to GitHub Pages**. The deployment job links to the report. History uses the latest 20 retained saves from your default branch, including runs saved without publishing. Every pull request (and merge group, if enabled) runs verification; those results are downloadable from their Actions run, do not enter History, and do not deploy to Pages.

## The short version

The [workflow](.github/workflows/verify-and-report.yml) checks out the repo, verifies, saves the results, reports, and prepares a review-ready history with an AI Agent review offer on every run. It is the same file in every repo. The default robot, scenario and world are set in one config, [`.github/livingproof/verify.json`](.github/livingproof/verify.json):

```json
{
  "format": "livingproof-verifier-config/2.0.0",
  "trial": {
    "robot": "unitree-g1@5.3.1",
    "sim": "mujoco@9.3.21",
    "configuration": "playground",
    "scenario": "walk-hallway@0.2.0",
    "world": { "id": "hallway-open", "version": "0.2.0" }
  },
  "evaluators": [
    { "package": "livingproof-evaluator-run", "version": "3.2.1" },
    { "package": "livingproof-evaluator-scenario", "version": "2.6.1" }
  ]
}
```

The config names the robot, simulator, scenario, world and evaluators by `id@version`. By default, they come from the pinned Living Proof image (`RUNTIME` in the workflow), so you don't need copies of profiles, worlds or descriptors in your repo. The robot, simulator and evaluator versions must be the exact package versions installed in the image. The scenario revision and world version must be ones the image's installed catalogs ship or ones supplied by your own files (see [Add private scenarios and worlds](#add-private-scenarios-and-worlds)). If any of them is not, the verifier stops before it runs anything and writes no run. When you move `RUNTIME` to a new image, update the versions in the config to match it.

There is no `trial.name`, so the verifier names the trial from its scenario, configuration profile, robot id and simulator id, with no versions: `walk-hallway-playground-unitree-g1-mujoco`. That name is the report history key, so it stays the same when you move to new package versions. Set `trial.name` only if you want a different name; changing it starts a new history.

The example runs the [walk-hallway](https://github.com/Living-Proof-Labs/robot-capability-specs/tree/v5.0.0/specs/scenarios/walk-hallway) scenario, revision 0.2.0, with a Unitree G1 in MuJoCo in the open hallway world. The scenario sets the command and the time limit, and the report shows each step's verdict with a video of the trial.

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

You can run your own scenarios and worlds alongside the built-in catalog. Commit the files as plain JSON. The example files ship in this template under [`examples/private-catalog/`](examples/private-catalog/), where the workflow does not use them, so a new repo keeps the single default run until you copy them into place. You don't need to package them as Python or install anything else. This needs livingproof-verifier 20.20.0 or later, which the pinned Living Proof 17.9.33 image includes.

1. Copy the example into place, keeping the same paths under `.github/livingproof/`:

   ```sh
   cp -R examples/private-catalog/.github/livingproof/. .github/livingproof/
   ```

   That adds these files. To use your own scenario and world instead, replace the copied files and update `verify-private.json`:

   - `.github/livingproof/catalog/private-hallway/parameters.json`: the scenario. Use the same format as the supplied `private-walk-hallway` scenario (`livingproof-scenario-parameters/0.1`).
   - `.github/livingproof/catalog/private-hallway/description.json`: optional human-readable description, beside `parameters.json`.
   - `.github/livingproof/catalog/private-hallway/world.json`: the world, in `livingproof-world/0.4` format for the MuJoCo example.
   - `.github/livingproof/verify-private.json`:

```json
{
  "format": "livingproof-verifier-config/2.0.0",
  "catalog": {
    "scenarios": [
      ".github/livingproof/catalog/private-hallway/parameters.json"
    ],
    "worlds": [
      ".github/livingproof/catalog/private-hallway/world.json"
    ]
  },
  "trial": {
    "robot": "unitree-g1@5.6.13",
    "sim": "mujoco@9.5.11",
    "configuration": "playground",
    "scenario": "private-walk-hallway@0.1.0",
    "world": {
      "id": "private-hallway-open",
      "version": "0.1.0"
    }
  },
  "evaluators": [
    {
      "package": "livingproof-evaluator-run",
      "version": "3.2.7"
    },
    {
      "package": "livingproof-evaluator-scenario",
      "version": "2.8.4"
    },
    {
      "package": "livingproof-evaluator-health",
      "version": "2.3.28"
    }
  ]
}
```

2. Keep `.github/livingproof/verify.json` for the built-in scenario. The workflow runs it first, then runs the private configuration in the same job. Both runs write to the same results folder and are saved separately under their default `livingproof-results-<run-id>-r1` names. The Report and Prepare the review-ready history steps combine both runs into one report.
3. Remove `.github/livingproof/verify-private.json` to return to the original single run.

The example is a robot inspecting a building corridor. The corridor is 1.50 m wide, greater than the 915 mm (36 in) minimum clear width for an accessible walking surface in the [2010 ADA Standards, §403.5.1](https://www.ada.gov/law-and-regs/design-standards/2010-stds/). The Unitree G1 walks from the entrance to the exit, and the scenario checks that it reaches the exit without hitting a wall, leaving its route, or falling. This example uses the ADA width only as a reference; a passing run is not an accessibility certification.

The verifier requires absolute catalog paths ([livingproof-verifier#200](https://github.com/Living-Proof-Labs/livingproof-verifier/issues/200) tracks accepting relative ones). The workflow converts the repository-relative paths in `verify-private.json` into absolute paths under `GITHUB_WORKSPACE` and writes a temporary resolved configuration. Verify Action mounts your repository read-only at the same path inside the container.

Each `catalog.scenarios` entry is a `parameters.json` file or a directory of scenarios. Each `catalog.worlds` entry is a `world.json` file or a directory of worlds. A private scenario can use a built-in world or a private world, but it must name the exact world id and version declared in its `parameters.json`. Give your own files distinct ids, for example with your organization's prefix. Scenario ids use lowercase letters, digits and hyphens. The verifier refuses a private entry that repeats a built-in id and version unless you explicitly request an override:

```json
{"path": ".github/livingproof/catalog/private-hallway/parameters.json", "override": true}
```

Two extra entries that define the same id are always refused.

The private example passed in [release qualification run 52902013731](https://github.com/Living-Proof-Labs/release-qualification/actions/runs/52902013731) on Living Proof 17.9.33.

### Deliver the files in an extended image

You can instead copy the same files into your own image. This is an alternative to the mounted-file steps above. In your repository, copy [`examples/private-catalog/extended-image/Dockerfile.private`](examples/private-catalog/extended-image/Dockerfile.private) to `.github/livingproof/Dockerfile.private`:

```dockerfile
ARG RUNTIME
FROM ${RUNTIME}
COPY .github/livingproof/catalog/private-hallway/ /opt/customer/private-hallway/
```

Replace the three mounted-catalog steps with these steps, immediately before **Report**:

```yaml
      - name: Build extended image
        if: ${{ hashFiles('.github/livingproof/verify-private.json') != '' }}
        shell: bash
        run: docker build --network none --build-arg "RUNTIME=$RUNTIME" -t customer-livingproof:private -f .github/livingproof/Dockerfile.private .

      - name: Verify private scenario
        id: verify-private
        if: ${{ hashFiles('.github/livingproof/verify-private.json') != '' }}
        uses: Living-Proof-Labs/verify-action@3e85ad7847d40e9c97f311897eb6c2bf699f8643 # v1.8.0
        with:
          commit: ${{ github.event.pull_request.head.sha || github.sha }}
          config: .github/livingproof/verify-private.json
          output: ${{ runner.temp }}/livingproof-results
          image: customer-livingproof:private

      - name: Save private results
        id: results-private
        if: ${{ hashFiles('.github/livingproof/verify-private.json') != '' }}
        uses: Living-Proof-Labs/livingproof-results-github-actions@3ec5c61be64e3cfdddcc6b953da879c49ea67f96 # v4.8.1
        with:
          source: ${{ runner.temp }}/livingproof-results
          run-id: ${{ steps.verify-private.outputs.run_id }}
```

In `.github/livingproof/verify-private.json`, set the catalog paths to `/opt/customer/private-hallway/parameters.json` and `/opt/customer/private-hallway/world.json`, as in [`examples/private-catalog/extended-image/verify-private.json`](examples/private-catalog/extended-image/verify-private.json). You can also publish the extended image to a registry and pass its digest to `image`. Leave the Report and review-history steps on `RUNTIME`.

### Offline packages

Verification and grading read the built-in catalog from the image and your scenario and world definitions from the delivered files. The workflow doesn't check out or download another scenario or world repository. GitHub still checks out your own repository and downloads the actions and container image before verification.

If you also need a private robot or another package, either build it into your extended image beforehand or add these inputs to the relevant Verify steps:

```yaml
artifacts: dist/my_robot-1.0.0-my_platform.whl
checksums: dist/SHA256SUMS
```

`artifacts` is a space-separated list of local wheel files, and `checksums` is a file containing their SHA-256 checksums. Supply dependency wheels too when they are not already in the image. Update the robot, simulator or evaluator versions in your configuration to match. Don't set `packages` or `verifier-version` for an offline run: those inputs install packages from PyPI. Scenario and world files need none of these inputs.

### Keep private reports private

Each run copies the scenario to `scenario/parameters.json`, its optional description to `scenario/description.json`, and the world to `world/world.json`, inside `runs/<run-id>/`. The evaluators grade from these copies. If your definitions are private, keep your repository private, restrict access to workflow artifacts, and don't publish those runs to a public GitHub Pages site. Saved artifacts and later history reports retain these copies as well.

## Bring your own robot

1. Implement the [robot interface](https://github.com/Living-Proof-Labs/livingproof-robot/blob/v1.4.2/README.md). See [how G1 implements it](https://github.com/Living-Proof-Labs/livingproof-unitree-g1/blob/v2.10.0/src/lpl_g1/robot.py).
2. Choose a [simulator provider](https://github.com/Living-Proof-Labs/livingproof-sim/blob/v1.5.0/README.md) and include both packages in your pinned runtime image.
3. Name them in `.github/livingproof/verify.json` as `id@version`.

## Releases

The [release workflow](.github/workflows/release.yml) uses Living Proof’s Release Action and Conventional Commits to publish GitHub releases from protected `main`. Protect `main` in your new repo to enable releases. Set the `RELEASES_ENABLED` repository variable to `false` to skip publishing. No custom secret is needed.

Dependency pins are updated manually after release qualification. Renovate is disabled in this template.

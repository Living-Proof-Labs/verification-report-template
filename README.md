# Verification report template

Build robots? Run simulation tests for one model or a whole set, then see what happened in reports from your own GitHub repo.

## Get your first report

1. Click **Use this template** to create a repo.
2. Go to **Actions → Verify and report → Run workflow**.
3. Each pair uploads its own report artifact, `livingproof-report-<run>-<attempt>-<pair>`. Download and unzip one. Serve the folder with a local web server, or [publish it with GitHub Pages](#share-a-report).

The original Results archive for each trial is named `livingproof-results-<run-id>-r1` using the saved Living Proof run ID. The report artifact names above stay the same.

The starter runs two pairs: a real Unitree G1 in MuJoCo, and a mock robot and simulator. [See the live G1 report](https://docs.livingprooflabs.com/verification-report-template/).

## What the G1 trial tests

The G1 row runs the [walk-hallway](https://github.com/Living-Proof-Labs/robot-capability-specs/tree/v5.0.0/specs/scenarios/walk-hallway) scenario, revision 0.2.0, in the open hallway world (hallway-open 0.2.0, which declares the hallway as its boundaries). The scenario's route is 5.5 m from the entrance to the exit. The simulator does not apply the scenario's start pose yet, so the robot spawns at the hallway centre and reaches the exit after about 3 m. It is commanded to walk straight ahead at 0.5 m/s and must reach the exit within 27 s, stay upright, never touch a wall and stay within its lateral limit of the centreline.

[`g1-mujoco.json`](.github/livingproof/g1-mujoco.json) is a `livingproof-verifier-config/2.0.0` config and sets everything the run needs. It names no evidence manifest: the verifier writes that itself, copies the scenario spec and the world into the run, and names both in `run.json`.

- `scenario`: `walk-hallway@0.2.0`. The scenario evaluator grades against the limits in `specs_root` (below), and records the sha256 of their canonical JSON in `thresholds.json`. Those limits match the robot-capability-specs release linked above.
- `duration_s`: 27, the scenario's time limit (2 × 5.5 m ÷ 0.5 m/s + 5 s).
- `command`: `{"velocity_command": [0.5, 0, 0]}`, the scenario's forward command.
- `world`, `robot_profile` and `configuration_profile`: the world document, and copies of the G1 robot profile and its `playground` configuration profile from livingproof-unitree-g1 v5.0.1. The scenario's limits read the hallway width, the robot's width and class, and its fall height from them.
- `specs_root` and `worlds_root`: the two catalog checkouts the scenario evaluator grades walk-hallway 0.2.0 from. `catalog/specs` holds `specs/scenarios/walk-hallway/parameters.json` from robot-capability-specs v5.0.0, and `catalog/worlds` holds `worlds/hallway-open/0.2.0/world.json` from livingproof-worlds v2.0.0 (sha256 fe8c81dc891c91f5793529eccd4604e18dc3fdd817293416287e133bb8a7db61), which is also the `world` document. Both are byte copies in [`catalog`](.github/livingproof/catalog). The evaluator refuses the run without them, and it checks the world's sha256 against the one the run recorded.
- Two evaluators: [Run Integrity](.github/livingproof/run-integrity.json), which checks that the evidence is complete, and the [scenario evaluator](.github/livingproof/scenario-evaluator.json), copied from livingproof-evaluator-scenario v1.17.1, which grades each step of the scenario.

The report names the scenario and shows each step's verdict, and the run records a video of the trial. A 2.0.0 config needs the `livingproof` image 16.0.0 or later (livingproof-verifier 18.0.0), pinned as `RUNTIME` in the workflow. Older images refuse it, and 16.0.0 refuses a 1.0.0 config, so move the config and `RUNTIME` together.

## See how it fits together

```mermaid
flowchart LR
    A["Robot + simulator"] --> B["Verify"]
    B --> C["Saved results"]
    C --> D["Report"]
```

The [workflow](.github/workflows/verify-and-report.yml) runs each pair in parallel. In short:

```yaml
# One row per robot/simulator pair
strategy:
  matrix:
    include:
      - name: g1-mujoco
        robot: g1
        sim: mujoco
        config: .github/livingproof/g1-mujoco.json
      - name: mock
        robot: mock
        sim: mock
```

```yaml
# Each job, with inputs omitted
steps:
  - uses: Living-Proof-Labs/verify-action@v1.5.2
  - uses: Living-Proof-Labs/livingproof-results-github-actions@v4.1.0
  - uses: Living-Proof-Labs/report-action@v1.3.0
```

## Record a late review

Start with a retained original produced by **Verify and report** on `main`.
Its Results archive is named `livingproof-results-<run-id>-r1`. Before
submitting a review, inspect the primary observations, then get approval
for the exact verdict, rationale, and submission mode.

Set `LIVINGPROOF_REVIEW_ROOT` to the HTTPS base your review-report
publisher uses. In **Actions → Record a late review**, supply the saved
Living Proof run ID, the SHA-256 of the exact original or current
predecessor `run.json`, and the approved review. Dry run is on by default.
A non-dry submission writes a new Results revision and a standalone
report artifact, without starting the robot or changing the original or
recorded grade. Every revision for that run renders the same path under
the configured base.

The receiver does not deploy Pages. A public publisher should select only
runs explicitly approved for Pages and use the latest verified revision
of each. Do not substitute a repository-wide artifact prefix for that
selection. The original and predecessor Results must still be retained.

## Bring your own robot

1. Implement the [robot interface](https://github.com/Living-Proof-Labs/livingproof-robot/blob/v1.4.2/README.md). See [how G1 implements it](https://github.com/Living-Proof-Labs/livingproof-unitree-g1/blob/v2.10.0/src/lpl_g1/robot.py).
2. Choose a [simulator provider](https://github.com/Living-Proof-Labs/livingproof-sim/blob/v1.5.0/README.md) and include both providers in your pinned runtime image.
3. Add a matrix row with their registered names and a `config` path for your test. Run large matrices manually to keep PRs quick.

## Share a report

Enable **GitHub Actions** as the Pages source, then start a fresh run on `main` with **publish-pages** on. Open the URL in **Deploy report**. With more than one pair, the first matrix row's report is at that URL and each pair's report is at `reports/<pair>/`. Only publish data you want public.

For versioning, the [release workflow](.github/workflows/release.yml) publishes from protected `main`.

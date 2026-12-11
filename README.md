# Verification report template

Build robots? Run simulation tests for one model or a whole set, then see what happened in reports from your own GitHub repo.

## Get your first report

1. Click **Use this template** to create a repo.
2. Go to **Actions → Verify and report → Run workflow**.
3. Each pair uploads its own report artifact, `livingproof-report-<run>-<attempt>-<pair>`. Download and unzip one. Serve the folder with a local web server, or [publish it with GitHub Pages](#share-a-report).

The starter runs two pairs: a real Unitree G1 in MuJoCo, and a mock robot and simulator. [See the live G1 report](https://docs.livingprooflabs.com/verification-report-template/).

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
  - uses: Living-Proof-Labs/verify-action@v1.3.0
  - uses: Living-Proof-Labs/livingproof-results-github-actions@v2.1.0
  - uses: Living-Proof-Labs/report-action@v1.3.0
```

## Bring your own robot

1. Implement the [robot interface](https://github.com/Living-Proof-Labs/livingproof-robot/blob/v1.4.2/README.md). See [how G1 implements it](https://github.com/Living-Proof-Labs/livingproof-unitree-g1/blob/v2.10.0/src/lpl_g1/robot.py).
2. Choose a [simulator provider](https://github.com/Living-Proof-Labs/livingproof-sim/blob/v1.5.0/README.md) and include both providers in your pinned runtime image.
3. Add a matrix row with their registered names and a `config` path for your test. Run large matrices manually to keep PRs quick.

## Share a report

Enable **GitHub Actions** as the Pages source, then start a fresh run on `main` with **publish-pages** on. Open the URL in **Deploy report**. With more than one pair, the first matrix row's report is at that URL and each pair's report is at `reports/<pair>/`. Only publish data you want public.

For versioning, the [release workflow](.github/workflows/release.yml) publishes from protected `main`.

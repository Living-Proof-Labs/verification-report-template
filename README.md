# Verification report template

A GitHub starter for running Living Proof Verify and Report in a repository you own.

[See the published sample report](https://docs.livingprooflabs.com/verification-report-template/). It shows a mock run.

1. Choose **Use this template**.
2. Open **Actions → Verify and report → Run workflow**.
3. Download the results and report artifacts from the completed run.

The starter uses a **mock robot and simulator**. A green run proves the workflow can save a result and render that exact result; it does not verify a real robot. By default the workflow only uploads artifacts. No repository app code, CLI setup, or custom secrets are needed.

The reference Unitree G1 + MuJoCo trial is a follow-up once [the MuJoCo provider](https://github.com/Living-Proof-Labs/livingproof-sim-mujoco/issues/382) and compatible runtime are released.

## Choose robot and simulator pairs

Edit `strategy.matrix.include` in [Verify and report](.github/workflows/verify-and-report.yml). Each row is one pair, with a unique URL-friendly `name` and registered `robot` and `sim` names. The default runs only `mock` + `mock`. A custom pair also needs a `config` path under `.github/livingproof/` and a pinned runtime image that contains those providers. It does not inherit the mock evaluator.

Pull requests that change this workflow or its provider configs run the matrix. If your matrix gets expensive, remove the `pull_request` trigger and run it manually.

## Publish the report (optional)

In **Settings → Pages**, set **Source** to **GitHub Actions**. Run **Verify and report** from `main` with **publish-pages** enabled. Open the URL in the workflow’s **Deploy report** job. To publish again, start a fresh run instead of using **Re-run jobs**.

Pages serves the reports directly, without the docs site or theme. The site root opens the first pair’s report. With multiple pairs, each report is also at `reports/<name>/` under the deployed site URL; there’s no custom landing page. A recorded FAIL or INCONCLUSIVE is still a report. If any job cannot produce a report, the run leaves the previous site in place. Report files include recorded run data, so publish only data you’re willing to make public.

## Releases

The [release workflow](.github/workflows/release.yml) uses Living Proof’s Release Action and Conventional Commits to publish GitHub releases from protected `main`. Protect `main` in your new repo to enable releases. Set the `RELEASES_ENABLED` repository variable to `false` to skip publishing. No custom secret is needed.

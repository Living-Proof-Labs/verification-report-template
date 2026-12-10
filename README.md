# Verification report template

A GitHub starter for running Living Proof Verify and Report in a repository you own.

[See the published sample report](https://docs.livingprooflabs.com/verification-report-template/). It shows a mock run.

1. Choose **Use this template**.
2. Open **Actions → Verify and report → Run workflow**.
3. Download the results and report artifacts from the completed run.

The starter uses a **mock robot and simulator**. A green run proves the workflow can save a result and render that exact result; it does not verify a real robot. By default the workflow only uploads artifacts. No repository app code, CLI setup, or custom secrets are needed.

The reference Unitree G1 + MuJoCo trial is a follow-up once [the MuJoCo provider](https://github.com/Living-Proof-Labs/livingproof-sim-mujoco/issues/382) and compatible runtime are released.

## Publish the report (optional)

In **Settings → Pages**, set **Source** to **GitHub Actions**. Run **Verify and report** from `main` with **publish-pages** enabled. Open the URL in the workflow’s **Deploy report** job.

Pages serves only the standalone report, without the docs site or theme. The report includes its recorded run data, so turn this on only for results you’re willing to make public.

## Releases

The [release workflow](.github/workflows/release.yml) uses Living Proof’s Release Action and Conventional Commits to publish GitHub releases from protected `main`. Protect `main` in your new repo to enable releases. Set the `RELEASES_ENABLED` repository variable to `false` to skip publishing. No custom secret is needed.

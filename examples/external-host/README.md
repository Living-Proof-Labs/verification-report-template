<!-- SPDX-License-Identifier: Apache-2.0 -->

# External static-host deploy examples (inactive)

These files are inactive reference replacements for the single `deploy-report`
job in [`.github/workflows/verify-and-report.yml`](../../.github/workflows/verify-and-report.yml).
They are **not** run automatically in this template repository.

See [`docs/external-static-hosting.md`](../../docs/external-static-hosting.md)
for when to switch off GitHub Pages or GitLab Pages, the full static-host
contract, directory-index rewrites, HTTP `404` behavior, and cache/compression
rules.

## Files

- [`deploy-s3.yml`](deploy-s3.yml): Amazon S3 + CloudFront using GitHub Actions
  OpenID Connect (OIDC).
- [`deploy-r2.yml`](deploy-r2.yml): Cloudflare R2 (S3-compatible endpoint) using
  a bucket-scoped API token.
- [`deploy-gcs.yml`](deploy-gcs.yml): Google Cloud Storage + Cloud CDN using
  Workload Identity Federation (OIDC).

## Before enabling any snippet

1. Set repository variable `REPORT_DEPLOY_TARGET` to `external`.
2. Replace every `<...>` placeholder (bucket name, role/provider, CDN ID,
   public site URL, and **full commit SHA** for each third-party cloud action).
3. Keep `concurrency` with `cancel-in-progress: false` and keep cloud write
   permissions strictly on the `deploy-report` job.
4. Keep `--keep`, `--protect`, and `--max-site-size-mb` explicit if you also
   enable `livingproof report versioned`, and verify pruned prefixes only after
   the new `reports/index.json` is live.
5. These templates have been checked syntactically and follow the verified
   `livingproof report versioned` static-host contract, but they have **not**
   been executed against live Amazon S3, Cloudflare R2, or Google Cloud Storage
   buckets.

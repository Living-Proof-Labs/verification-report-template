# Verification report template

A GitHub template for verifying your robot in simulation and publishing the results with Living Proof. No application language, CLI, or custom secrets are required.

**Not ready to copy yet.** The published G1 and MuJoCo packages do not yet run together through the simulator contract. See [MuJoCo #382](https://github.com/Living-Proof-Labs/livingproof-sim-mujoco/issues/382).

Once a compatible reference image is published:

1. Click **Use this template** to create your own repository.
2. In **Actions → Verify and report**, run the workflow with the reference image digest. It selects the reference Unitree G1 and MuJoCo.
3. Download the `livingproof-report-…` artifact from that run. Report reads the exact saved results artifact; it does not rerun verification or deploy a site.

To bring your own robot, install its provider in your runtime and change `robot: g1` in the workflow. Keep `sim: mujoco` and the reporting steps. The trial inputs live in `.github/livingproof/`.

This example records evidence and runs the integrity evaluator. It does not grade hallway capability.

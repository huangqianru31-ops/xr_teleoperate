# BrainCo Revo2 Work Summary

Date: 2026-05-20

## Issues Investigated

Today's main problem was that the BrainCo-controlled Revo2 hand could move, but it was delayed, not flexible enough, and could not reliably grasp the industrial cabinet handle or press the button. The robot was also sometimes visually close to the cabinet while still not reaching the functional contact points. A separate startup failure happened after a scene edit because `UsdFileCfg` in the current IsaacLab version does not accept `physics_material`.

## Root Causes

- BrainCo hand commands are normalized values, while the Revo2 simulation expects joint targets in radians. Using normalized values directly made the fingers under-close.
- Sim-side hand filtering and deadband added latency and swallowed small finger movements.
- The Revo2 hand actuator limits were conservative for contact-rich grasping.
- XR wrist positions needed slight reach scaling before G1 arm IK.
- Cabinet button and handle geometry/joint limits made interaction difficult and allowed unrealistic inward motion.
- The attempted `physics_material` parameter on a USD-file spawn was incompatible with the installed IsaacLab API.

## Final Parameter Changes

- `assets/brainco_hand/brainco.yml`: set both BrainCo `low_pass_alpha` values to `0.9`.
- `teleop/teleop_hand_and_arm.py`: added `--arm-reach-scale`; default is `1.12` for BrainCo simulation.
- `teleop/robot_control/robot_arm_ik.py`: scales XR wrist translation before G1 IK when requested.
- `action_provider/action_provider_dds.py`: maps BrainCo `0..1` commands to Revo2 joint upper ranges `[1.52, 1.05, 1.47, 1.47, 1.47, 1.47]`; sim-side BrainCo filter alpha is `1.0`, deadband is `0.0`.
- `tasks/common_observations/brainco_state.py`: normalizes Revo2 radians back to BrainCo-style state feedback.
- `robots/revo2.py`: raises Revo2 hand effort, velocity, stiffness, and damping settings for faster, firmer grasping.
- `industrial_cabinet_simple.urdf`: thickens/raises button and handle geometry, limits button travel to `0.0..0.035`, and prevents the latch handle from folding inward.
- `base_scene_industrial_cabinet_simple.py`: updates cabinet target offsets and actuator gains; removes incompatible `physics_material` from `UsdFileCfg`.
- `sim_main.py`: defaults headless offscreen camera rendering to every 3 sim steps to reduce control-loop blocking.

## Data And Export

The latest validated episode was:

```text
teleop/utils/data/pick cube/episode_0007
```

It contains 503 frames and all three cameras are complete. It was converted to LeRobot format:

```text
converted_lerobot/local/pick_cube_brainco_revo2_episode_0007
```

The export zip is:

```text
converted_lerobot/local/pick_cube_brainco_revo2_episode_0007.zip
```

## Model Handoff Package

The G1 + BrainCo/Revo2 and industrial cabinet model/config package was prepared at:

```text
share_packages/g1_brainco_revo2_industrial_cabinet_models_20260520.zip
```

It includes the robot/cabinet URDF and USD assets, related IsaacLab configs, XR teleop configs, README, manifest, and git diffs for review.

## Verification

- `check_episode_cameras.py` passed on `episode_0007`.
- `py_compile` passed for edited teleop and IsaacLab Python files.
- Cabinet USD was regenerated after URDF edits.
- The Isaac startup crash caused by `physics_material` has been fixed.

## Remaining Work

The hand is improved but still needs real headset testing. Next tuning should focus on grasp reliability, final reach scale, and cabinet contact geometry after watching the hand touch the handle/button in simulation.

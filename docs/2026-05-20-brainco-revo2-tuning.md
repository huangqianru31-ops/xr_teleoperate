# BrainCo Revo2 Teleoperation Tuning Log

Date: 2026-05-20

## Symptom

The BrainCo/Revo2 fingers could move, but motion was delayed and not flexible enough for grasping. Small finger corrections were difficult to express, while the previous issue of hand jitter had already been reduced.

## Diagnosis

The current control path had smoothing in both XR retargeting and the Isaac Sim DDS action provider. This made the hand stable, but the combined low-pass filters plus a `0.02 rad` deadband suppressed small grasp commands and increased perceived latency.

The issue is most likely a tuning problem rather than a hardware failure. Revo2/BrainCo hand behavior is also limited by its actuator count and joint mapping, so the target is responsive, stable grasping rather than perfect one-to-one finger motion.

## Changes Applied

| File | Parameter | Before | After | Reason |
| --- | --- | --- | --- | --- |
| `assets/brainco_hand/brainco.yml` | left `low_pass_alpha` | `0.2` | `0.5` | Reduce XR retargeting latency. |
| `assets/brainco_hand/brainco.yml` | right `low_pass_alpha` | `0.2` | `0.5` | Match left hand response. |
| `/home/zju/unitree_sim_isaaclab/action_provider/action_provider_dds.py` | `_brainco_filter_alpha` | `0.2` | `0.55` | Make sim-side hand targets follow commands faster. |
| `/home/zju/unitree_sim_isaaclab/action_provider/action_provider_dds.py` | `_brainco_deadband` | `0.02` | `0.005` | Preserve small finger corrections needed for grasping. |

Existing Revo2 actuator tuning in `/home/zju/unitree_sim_isaaclab/robots/revo2.py` was kept unchanged: hand effort `160`, velocity `120`, stiffness `1000`, damping `4.5`.

## Test Procedure

Restart both Isaac Sim and teleoperation after these changes. Config changes are not hot-reloaded.

```bash
pkill -9 -f sim_main.py
pkill -9 -f teleop_hand_and_arm.py
```

Start the sim with the BrainCo DDS debug flag enabled, then start teleop:

```bash
cd /home/zju/unitree_sim_isaaclab
python sim_main.py --headless --enable_cameras --device cpu \
  --task Isaac-Industrial-Cabinet-Panel-G129-Revo2-Joint \
  --enable_brainco_dds --robot_type g129 \
  --public_ip 192.168.0.18 --network_interface eno1 \
  --debug_brainco_hands --debug_brainco_interval 50
```

```bash
cd /home/zju/xr_teleoperate/teleop
python teleop_hand_and_arm.py --ee=brainco --sim --record --headless \
  --img-server-ip 192.168.0.18
```

## Next Tuning Steps

If the hand is still too slow, raise `low_pass_alpha` toward `0.65` and `_brainco_filter_alpha` toward `0.7`.

If jitter or random finger movement returns, lower `_brainco_filter_alpha` toward `0.45` or raise `_brainco_deadband` toward `0.008`.

If fingers move quickly but still cannot hold objects, check collision/contact settings and grasp target mapping instead of increasing velocity again.

## Update 2: Responsiveness And Reach

After a headset test, the fingers were still not flexible enough and the robot was too far from the cabinet buttons/handle. The latest recorded episode was also converted to LeRobot format.

### Additional Changes

| File | Parameter | Before | After | Reason |
| --- | --- | --- | --- | --- |
| `assets/brainco_hand/brainco.yml` | left `low_pass_alpha` | `0.5` | `0.75` | Prioritize faster finger response. |
| `assets/brainco_hand/brainco.yml` | right `low_pass_alpha` | `0.5` | `0.75` | Match left hand response. |
| `/home/zju/unitree_sim_isaaclab/action_provider/action_provider_dds.py` | `_brainco_filter_alpha` | `0.55` | `0.8` | Reduce sim-side command lag. |
| `/home/zju/unitree_sim_isaaclab/action_provider/action_provider_dds.py` | `_brainco_deadband` | `0.005` | `0.001` | Let very small finger corrections pass through. |
| `/home/zju/unitree_sim_isaaclab/tasks/g1_tasks/industrial_cabinet_panel_g1_29dof_dex3/industrial_cabinet_panel_g1_29dof_dex3_joint_env_cfg.py` | Revo2 `init_pos` | `(-2.5, -3.40, 0.8)` | `(-2.5, -3.60, 0.8)` | Move the robot about 20 cm closer to the cabinet. |

### LeRobot Conversion

Latest raw episode:

```text
teleop/utils/data/pick cube/episode_0003
```

Working copy used for conversion:

```text
converted_lerobot/raw_latest/pick_cube/episode_0000
```

Converted LeRobot dataset:

```text
converted_lerobot/local/pick_cube_brainco_revo2_20260520
```

Conversion command:

```bash
source ~/miniconda3/etc/profile.d/conda.sh
conda activate unitree_lerobot
cd /home/zju/unitree_lerobot
HF_LEROBOT_HOME=/home/zju/xr_teleoperate/converted_lerobot \
python unitree_lerobot/utils/convert_unitree_json_to_lerobot.py \
  --raw-dir /home/zju/xr_teleoperate/converted_lerobot/raw_latest \
  --repo-id local/pick_cube_brainco_revo2_20260520 \
  --robot-type Unitree_G1_Brainco_Sim
```

### Next Adjustment

If the hand becomes unstable or jittery, reduce `low_pass_alpha` to `0.65`, `_brainco_filter_alpha` to `0.65`, or raise `_brainco_deadband` to `0.003`.

If the robot is still too far from the cabinet, move Revo2 `init_pos` from `-3.60` to `-3.70` on the y axis. If the robot starts colliding with the cabinet at reset, move it back toward `-3.50`.

## Update 3: Stability Rollback

The previous responsiveness-first hand parameters made the fingers move without reliable user control, and the `-3.60` y-position placed the robot too close to the cabinet. This update moves both settings back to a more conservative middle point.

| File | Parameter | Before | After | Reason |
| --- | --- | --- | --- | --- |
| `assets/brainco_hand/brainco.yml` | left `low_pass_alpha` | `0.75` | `0.6` | Add smoothing back while keeping less lag than the original `0.2`. |
| `assets/brainco_hand/brainco.yml` | right `low_pass_alpha` | `0.75` | `0.6` | Match left hand response. |
| `/home/zju/unitree_sim_isaaclab/action_provider/action_provider_dds.py` | `_brainco_filter_alpha` | `0.8` | `0.45` | Reduce uncontrolled finger motion from noisy commands. |
| `/home/zju/unitree_sim_isaaclab/action_provider/action_provider_dds.py` | `_brainco_deadband` | `0.001` | `0.01` | Suppress small tracking noise while preserving intentional motion. |
| `/home/zju/unitree_sim_isaaclab/tasks/g1_tasks/industrial_cabinet_panel_g1_29dof_dex3/industrial_cabinet_panel_g1_29dof_dex3_joint_env_cfg.py` | Revo2 `init_pos` | `(-2.5, -3.60, 0.8)` | `(-2.5, -3.50, 0.8)` | Keep the robot closer than the original `-3.40`, but not as close as the failed test. |

If the hand is now stable but slightly slow, tune only one parameter at a time: first raise `low_pass_alpha` to `0.65`; if still slow, raise `_brainco_filter_alpha` to `0.55`. Do not lower `_brainco_deadband` below `0.005` unless the hand is stable.

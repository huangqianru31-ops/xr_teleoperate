# BrainCo Latency And Cabinet Physics Fix

Date: 2026-05-20

## Problem

The headset hand moved first, but the simulated Revo2 hand reacted much later. The previous close-gain attempt also made the mechanical hand feel hard to control. Separately, the cabinet button and handle could be pressed into the cabinet body, which is physically unreasonable.

## Hand Control Changes

| File | Parameter | Before | After | Reason |
| --- | --- | --- | --- | --- |
| `assets/brainco_hand/brainco.yml` | left `low_pass_alpha` | `0.65` | `0.8` | Reduce teleop retargeting latency. |
| `assets/brainco_hand/brainco.yml` | right `low_pass_alpha` | `0.65` | `0.8` | Match left hand response. |
| `/home/zju/unitree_sim_isaaclab/action_provider/action_provider_dds.py` | `_brainco_filter_alpha` | `0.55` | `1.0` | Disable sim-side low-pass delay. |
| `/home/zju/unitree_sim_isaaclab/action_provider/action_provider_dds.py` | `_brainco_deadband` | `0.008` | `0.0` | Stop swallowing small finger commands. |
| `teleop/robot_control/robot_hand_brainco.py` | `BRAINCO_CLOSE_GAIN` | `[1.0, 1.0, 1.45, 1.35, 1.25, 1.25]` | removed | Restore direct, controllable hand mapping. |
| `/home/zju/unitree_sim_isaaclab/sim_main.py` | headless camera `render_interval` default | `1` | `3` | Stop offscreen camera rendering from blocking every simulation/control step. |

This round prioritizes low latency and controllability. If the headset image feels too low-FPS, launch with `--render_interval 1`; if hand delay remains more important than image smoothness, try `--render_interval 5`.

## Cabinet Physics Changes

| File | Joint | Before | After | Reason |
| --- | --- | --- | --- | --- |
| `/home/zju/unitree_sim_isaaclab/assets/objects/industrial_cabinet_simple/industrial_cabinet_simple.urdf` | `button_joint` limit | `lower=0.0 upper=0.05` | `lower=-0.005 upper=0.0` | Prevent the button from moving inward through the cabinet. |
| same | `latch_handle_joint` limit | `lower=0.0 upper=1.10` | `lower=-1.10 upper=0.0` | Reverse allowed handle rotation so it does not fold into the cabinet. |

The previously requested height offset is kept:

```text
button_joint origin:        0.048 0.42 0.06
rotary_switch_joint origin: 0.055 0.32 -0.04
latch_handle_joint origin:  0.070 0.66 0.26
```

The cabinet USD was regenerated after the URDF change:

```bash
source ~/miniconda3/etc/profile.d/conda.sh
conda activate unitree_sim_env
cd /home/zju/unitree_sim_isaaclab
python tools/convert_industrial_cabinet_simple.py --headless --device cpu
```

## Test Plan

Restart Isaac Sim and teleop. First test hand latency with no object contact. If delay is gone but grasping is still poor, inspect whether the fingertips contact the object and whether the object slips. If the hand jitters, lower only `low_pass_alpha` to `0.7` before changing any sim-side filter.

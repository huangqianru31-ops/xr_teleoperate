# BrainCo Grasp And Cabinet Height Tuning

Date: 2026-05-20

## Problem

The previous stable hand parameters no longer moved without user control, but the Revo2/BrainCo fingers still did not close enough to grasp objects reliably. The cabinet button, rotary switch, and door handle also sat too low for comfortable interaction.

## Hand Changes

| File | Parameter | Before | After | Purpose |
| --- | --- | --- | --- | --- |
| `assets/brainco_hand/brainco.yml` | left `low_pass_alpha` | `0.6` | `0.65` | Slightly reduce retargeting latency. |
| `assets/brainco_hand/brainco.yml` | right `low_pass_alpha` | `0.6` | `0.65` | Match left hand response. |
| `/home/zju/unitree_sim_isaaclab/action_provider/action_provider_dds.py` | `_brainco_filter_alpha` | `0.45` | `0.55` | Let sim-side hand commands follow faster. |
| `/home/zju/unitree_sim_isaaclab/action_provider/action_provider_dds.py` | `_brainco_deadband` | `0.01` | `0.008` | Allow smaller intentional finger corrections. |
| `teleop/robot_control/robot_hand_brainco.py` | `BRAINCO_CLOSE_GAIN` | none | `[1.0, 1.0, 1.45, 1.35, 1.25, 1.25]` | Increase index/middle/ring/pinky closing strength without changing thumb channels. |

The close gain is applied after BrainCo command normalization and clipped to `[0.0, 1.0]`. This targets the observed issue that recorded finger commands had low four-finger closure values, especially on index and middle fingers.

## Cabinet Height Changes

| File | Joint | Before | After | Motion |
| --- | --- | --- | --- | --- |
| `/home/zju/unitree_sim_isaaclab/assets/objects/industrial_cabinet_simple/industrial_cabinet_simple.urdf` | `button_joint` origin | `0.048 0.42 -0.02` | `0.048 0.42 0.06` | Up `0.08 m`. |
| same | `rotary_switch_joint` origin | `0.055 0.32 -0.12` | `0.055 0.32 -0.04` | Up `0.08 m`. |
| same | `latch_handle_joint` origin | `0.070 0.66 0.18` | `0.070 0.66 0.26` | Up `0.08 m`. |

The cabinet USD was regenerated with:

```bash
source ~/miniconda3/etc/profile.d/conda.sh
conda activate unitree_sim_env
cd /home/zju/unitree_sim_isaaclab
python tools/convert_industrial_cabinet_simple.py --headless --device cpu
```

Updated generated assets include `industrial_cabinet_simple.usd` and files under `assets/objects/industrial_cabinet_simple/configuration/`.

## Test Notes

Restart both Isaac Sim and teleop before testing. If the hand starts moving without user control again, first reduce `_brainco_filter_alpha` back to `0.45`. If grasping is still too weak but the hand is stable, increase only `BRAINCO_CLOSE_GAIN` for fingers `2..5` by `0.1` increments.

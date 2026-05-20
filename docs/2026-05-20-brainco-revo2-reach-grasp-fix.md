# BrainCo Revo2 Reach And Grasp Fix

Date: 2026-05-20

## Data Reviewed

Used the latest Revo2 recording:

```text
teleop/utils/data/pick cube/episode_0006/data.json
```

The episode has 1055 frames and was recorded with `Isaac-Industrial-Cabinet-Panel-G129-Revo2-Joint`. The hand DDS state followed commands, but finger closure was conservative and the wrist joints repeatedly approached limits. This points to mapping/reach/contact issues rather than a fully broken DDS link.

## Changes

| Area | File | Before | After | Reason |
| --- | --- | --- | --- | --- |
| Finger mapping | `/home/zju/unitree_sim_isaaclab/action_provider/action_provider_dds.py` | 0-1 BrainCo command used directly as radians | multiply by `[1.52, 1.05, 1.47, 1.47, 1.47, 1.47]` | Revo2 joints need radian targets, so fingers now close fully. |
| State feedback | `/home/zju/unitree_sim_isaaclab/tasks/common_observations/brainco_state.py` | returned raw Revo2 radians over DDS | normalize by the same joint limits before DDS write | Keeps recorded/DDS hand state in BrainCo's 0-1 convention. |
| Retarget latency | `assets/brainco_hand/brainco.yml` | `low_pass_alpha: 0.8` | `0.9` | Reduce hand lag while keeping slight smoothing. |
| IK reach | `teleop/robot_control/robot_arm_ik.py` and `teleop/teleop_hand_and_arm.py` | no G1_29 reach scaling | default `--arm-reach-scale 1.12` for `--sim --ee=brainco` | Makes the same XR wrist motion reach slightly farther in sim. |
| Revo2 actuation | `/home/zju/unitree_sim_isaaclab/robots/revo2.py` | effort `160`, velocity `120`, stiffness `1000`, damping `4.5` | effort `220`, velocity `160`, stiffness `1400`, damping `3.2` | Faster, firmer finger closure for contact. |
| Button geometry | cabinet URDF | radius `0.055`, length `0.044`, shallow placement | radius `0.075`, length `0.070`, origin x `0.085` | Easier to hit without requiring fingertip-perfect alignment. |
| Button joint | cabinet URDF / scene | inward motion disabled | `0.0..0.035`, softer drive | Button can be pressed again but stays limited. |
| Handle geometry | cabinet URDF | thin handle geometry | thicker/longer collision geometry | Easier to hook and grasp. |
| Target frames | scene cfg | button `(0.03,0,0)`, handle `(0.185,0,-0.18)` | button `(0.06,0,0)`, handle `(0.23,0,-0.20)` | Visual/debug targets now sit closer to reachable contact points. |
| Contact | scene cfg | default material | friction max, static `2.5`, dynamic `2.0` | Reduce slipping off handle/button. |

## Asset Regeneration

Regenerated the cabinet USD after URDF changes:

```bash
source ~/miniconda3/etc/profile.d/conda.sh
conda activate unitree_sim_env
cd /home/zju/unitree_sim_isaaclab
python tools/convert_industrial_cabinet_simple.py --headless --device cpu
```

Output timestamp: `2026-05-20 18:33:48 +0800`.

## Next Test

Restart both Isaac Sim and teleop. Use the default Revo2 teleop command first. If the hand overshoots or feels too far forward, lower `--arm-reach-scale` to `1.08`; if it still cannot touch, raise it to `1.16`.

# Repository Guidelines

## Project Structure & Module Organization

`teleop/teleop_hand_and_arm.py` is the main entry point for XR teleoperation. Robot-specific control code lives in `teleop/robot_control/`, shared helpers and dataset tools live in `teleop/utils/`, and XR/image service packages are under `teleop/televuer/` and `teleop/teleimager/`. Robot models, URDF/XML files, hand configs, and STL meshes are stored in `assets/`; documentation images are in `img/`. Keep generated recordings in the configured task directory, normally `teleop/utils/data/`, and avoid committing large session outputs.

## Build, Test, and Development Commands

Create the recommended environment from the README before running robot code:

```bash
conda create -n tv python=3.10 pinocchio=3.1.0 numpy=1.26.4 -c conda-forge
conda activate tv
pip install -r requirements.txt
pip install -e teleop/teleimager --no-deps
pip install -e teleop/televuer
```

Run local simulation teleoperation from `teleop/`:

```bash
python teleop_hand_and_arm.py --ee=dex3 --sim --record
```

Start image services with `teleimager-server` or `python -m teleimager.image_server`; verify clients with `teleimager-client --host 127.0.0.1`. Check recorded episode camera completeness with:

```bash
python teleop/utils/check_episode_cameras.py teleop/utils/data/<episode_dir>
```

## Coding Style & Naming Conventions

Use Python 3.10-compatible code unless editing `teleimager`, which supports Python 3.8 to 3.11. Follow existing PEP 8 style: four-space indentation, `snake_case` for functions and variables, `CamelCase` for controller classes, and uppercase constants for state flags. Prefer explicit argparse flags and descriptive robot names such as `G1_29`, `H1_2`, `dex3`, or `inspire_dfx`.

## Testing Guidelines

There is no central pytest suite. Treat `teleop/televuer/example/test_televuer.py` and `test_tv_wrapper.py` as interactive smoke tests, usually requiring certificates and image services. For data changes, run `check_episode_cameras.py` on a representative episode. For robot-control changes, validate in `--sim` mode before hardware use.

## Commit & Pull Request Guidelines

Recent history uses short imperative commit subjects, for example `Add teleop dataset validation helper` and `Fix color assignment to use BGR format`. Keep commits focused. Pull requests should describe the affected robot/device mode, list commands or hardware checks performed, link related issues, and include screenshots or logs when changing XR display, camera streaming, or recording behavior.

## Security & Configuration Tips

Do not commit private certificates, keys, host-specific IPs, or generated `server_ext.cnf` files. Prefer `~/.config/xr_teleoperate/` or `XR_TELEOP_CERT` and `XR_TELEOP_KEY` for local certificate paths. Confirm DDS network interface settings before hardware tests.

# Isaac Sim / Isaac Lab Image

[日本語](IsaacSim.ja.md) | English

## Included Image Definitions

| Image Name | Isaac Sim | Isaac Lab | Python | NVIDIA driver | CUDA |
|-----------|-----------|-----------|--------|---------------|------|
| [`isaacsim6.2`](../lib/imagebuilder/isaacsim6.2/) | 6.2.0 | v3.0.0 | 3.12 | 580 | 13.0 |

Isaac Lab 3.x requires NVIDIA driver `580.65.06` or newer, because its default PyTorch build
targets CUDA 13.0.

### Supported instance types

The image installs the **open** GPU kernel module (`nvidia-open-580`), which NVIDIA supports on
Turing and later GPUs. That covers every current GPU instance family: `g5` (A10G), `g6` (L4),
`g6e` (L40S) and `g7` (RTX PRO Blackwell). Pre-Turing families such as `p3` (V100) and `g3`
(M60) are not supported.

The proprietary kernel module is deliberately not used. NVIDIA supports it only up to Blackwell,
so it cannot load on `g7`. The build fails during driver verification if the proprietary flavor
is ever installed instead.

### Included in the AMI

- NVIDIA GPU drivers + CUDA Toolkit
- NICE DCV server + automatic console session
- NVIDIA Isaac Sim (pip package)
- NVIDIA Isaac Lab
- ROS2 Jazzy (Desktop + rosbridge)
- AWS SSM Agent
- Miniconda (Python environment management)

## Launching Isaac Sim

After connecting to the remote desktop via DCV, open a terminal.

```bash
conda activate env_isaaclab
isaacsim
```

First launch may take several minutes while assets are loaded.

## Running Isaac Lab

Isaac Lab 3.x defaults to headless mode. Add `--viz kit` to display the GUI.

```bash
conda activate env_isaaclab
cd ~/IsaacLab

# Tutorial: Launch an empty simulation environment
python scripts/tutorials/00_sim/create_empty.py --viz kit

# Reinforcement learning: Ant locomotion training
isaaclab train --rl_library rsl_rl --task Isaac-Ant --viz kit

# List the registered tasks and the backends each one supports
isaaclab train --help
```

Isaac Lab 3.0 dropped the `-v0` suffix from task names, so `Isaac-Ant-v0` is now `Isaac-Ant`.
Tasks run on the Newton physics backend by default; pass `physics=isaacsim_physx` to use the
Isaac Sim PhysX backend instead.

Use the `isaaclab` command rather than `./isaaclab.sh`, which is deprecated and will be
removed in Isaac Lab 3.1.

## ROS2 Integration

```bash
conda activate env_isaaclab
export ROS_DISTRO=jazzy
export RMW_IMPLEMENTATION=rmw_fastrtps_cpp
isaacsim
```

In a separate terminal:

```bash
source /opt/ros/jazzy/setup.bash
ros2 topic list
```

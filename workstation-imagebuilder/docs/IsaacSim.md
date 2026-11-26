# Isaac Sim / Isaac Lab Image

[日本語](IsaacSim.ja.md) | English

## Included Image Definitions

| Image Name | Isaac Sim | Isaac Lab | Python |
|-----------|-----------|-----------|--------|
| [`isaacsim6.0`](../lib/imagebuilder/isaacsim6.0/) | 6.0.1 | v3.0.0-beta2.patch1 | 3.12 |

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
./isaaclab.sh train --rl_library rsl_rl --task Isaac-Ant-v0 --viz kit
```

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

# Isaac Sim / Isaac Lab イメージ

日本語 | [English](IsaacSim.md)

## 同梱イメージ定義

| イメージ名 | Isaac Sim | Isaac Lab | Python |
|-----------|-----------|-----------|--------|
| [`isaacsim6.0`](../lib/imagebuilder/isaacsim6.0/) | 6.0.1 | v3.0.0-beta2.patch1 | 3.12 |

### AMI に含まれるもの

- NVIDIA GPU ドライバ + CUDA Toolkit
- NICE DCV サーバ + 自動コンソールセッション
- NVIDIA Isaac Sim（pip パッケージ）
- NVIDIA Isaac Lab
- ROS2 Jazzy (Desktop + rosbridge)
- AWS SSM Agent
- Miniconda（Python 環境管理）

## Isaac Sim の起動

DCV でリモートデスクトップに接続した後、ターミナルを開きます。

```bash
conda activate env_isaaclab
isaacsim
```

初回の起動ではアセットの読み込みに数分かかります。

## Isaac Lab の実行

Isaac Lab 3.x ではデフォルトがヘッドレスモードのため、GUI を表示するには `--viz kit` を指定します。

```bash
conda activate env_isaaclab
cd ~/IsaacLab

# チュートリアル: 空のシミュレーション環境を起動
python scripts/tutorials/00_sim/create_empty.py --viz kit

# 強化学習: Ant の歩行トレーニング
./isaaclab.sh train --rl_library rsl_rl --task Isaac-Ant-v0 --viz kit
```

## ROS2 との連携

```bash
conda activate env_isaaclab
export ROS_DISTRO=jazzy
export RMW_IMPLEMENTATION=rmw_fastrtps_cpp
isaacsim
```

別のターミナルで:

```bash
source /opt/ros/jazzy/setup.bash
ros2 topic list
```

# Isaac Sim / Isaac Lab イメージ

日本語 | [English](IsaacSim.md)

## 同梱イメージ定義

| イメージ名 | Isaac Sim | Isaac Lab | Python | NVIDIA ドライバ | CUDA |
|-----------|-----------|-----------|--------|----------------|------|
| [`isaacsim6.2`](../lib/imagebuilder/isaacsim6.2/) | 6.2.0 | v3.0.0 | 3.12 | 580 | 13.0 |

Isaac Lab 3.x は NVIDIA ドライバ `580.65.06` 以降を要求します。既定の PyTorch ビルドが
CUDA 13.0 向けのためです。

### 対応インスタンスタイプ

このイメージは **open** 版の GPU カーネルモジュール（`nvidia-open-580`）を入れます。NVIDIA が
Turing 以降の GPU で対応しているもので、現行の GPU インスタンスファミリをすべて含みます
（`g5` の A10G、`g6` の L4、`g6e` の L40S、`g7` の RTX PRO Blackwell）。Turing より前の
`p3`（V100）や `g3`（M60）は対象外です。

proprietary 版のカーネルモジュールは意図的に使っていません。NVIDIA の対応が Blackwell の
手前までで、`g7` ではロードできないためです。万一 proprietary 版が入った場合は、ドライバの
検証ステップでビルドが失敗します。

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
isaaclab train --rl_library rsl_rl --task Isaac-Ant --viz kit

# 登録済みタスクと、各タスクが対応するバックエンドの一覧
isaaclab train --help
```

Isaac Lab 3.0 でタスク名から `-v0` が外れました（`Isaac-Ant-v0` は `Isaac-Ant` になります）。
タスクは既定で Newton 物理バックエンドで動きます。Isaac Sim の PhysX を使う場合は
`physics=isaacsim_physx` を指定してください。

`./isaaclab.sh` は非推奨で Isaac Lab 3.1 で削除されるため、`isaaclab` コマンドを使ってください。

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

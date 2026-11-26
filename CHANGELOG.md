# Changelog

## Unreleased

### `workstation-imagebuilder`: イメージ定義を GA 構成に更新

`isaacsim6.0` を `isaacsim6.2` にリネームし、Isaac Lab を beta から GA の `v3.0.0` に、
Isaac Sim を `6.2.0` に上げました。イメージ名は Isaac Sim のバージョンに追従します。

Isaac Lab 3.0 の要求に合わせて **NVIDIA ドライバを 580 系、CUDA Toolkit を 13.0 に
上げています**（既定の PyTorch ビルドが CUDA 13.0 向けで、ドライバ `580.65.06` 以降が
必要）。ドライバが対応する GPU を持つインスタンスタイプを選んでください。

Isaac Lab 3.0 でタスク名から `-v0` が外れたため、ドキュメントのコマンド例も
`Isaac-Ant-v0` から `Isaac-Ant` に変えています。

### セキュリティ: Isaac Lab 2.x を固定していたサンプルの削除

`isaacsim-workstation` サンプルと、`workstation-imagebuilder` の `isaacsim5.1`
イメージ定義を削除しました。どちらも CVE-2026-65141（Isaac Lab の
`string_to_callable()` における eval injection、CVSS 7.8）の影響を受ける
Isaac Lab 2.x を固定していました。

Isaac Sim 5.1 を保ったまま修正版を入れることはできません。修正は Isaac Lab 3.x
にのみ提供されており 3.x は Python 3.12 を要求しますが、Isaac Sim 5.1 の pip
wheel は cp311 しか配布されていないためです。Isaac Sim 6.x を使う `isaacsim6.0`
に移行してください。

**すでに `isaacsim5.1` または `isaacsim-workstation` でワークステーションを構築
している場合、その環境には脆弱な Isaac Lab が残ります。** イメージ定義の削除は
再ビルドを止めるだけで、稼働中の環境は直りません。`isaacsim6.0` で AMI を
作り直してください。

[0.0.1] Preview

- Amazon SageMaker HyperPodの環境構築に必要なcdkのサンプル

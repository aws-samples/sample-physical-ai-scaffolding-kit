# Changelog

## Unreleased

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

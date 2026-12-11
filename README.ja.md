[English](README.md) · [Türkçe](README.tr.md) · [Deutsch](README.de.md) · [العربية](README.ar.md) · [Kurmancî](README.ku.md) · [Español](README.es.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md)

# NextID

[ワークフローとアルゴリズム（英語）](docs/WORKFLOW.md)

英語が文書の正本かつ既定の言語です。翻訳でもコマンドやパスは変更しません。

> このページは英語の正本 README の概要です。コマンド、操作手順、その他の技術的な詳細は英語版にあります。 [詳細文書とリンク（英語）](README.md).

## 目的

NextID は NextLife の中核となる ID・アクセス管理製品です。人と許可されたワークロードが、アプリごとにアカウントを作らず、安全に認証できる共通の基盤を提供します。

## 範囲と境界

シングルサインオン、アカウントとセッション、ログアウト、資格情報の回復に対応します。NextRole が役割、グループ、方針を定め、NextID は承認済みの対応関係を適用し、各アプリがアクセスを制御します。共通基盤は NextID-Core、機関固有の非公開設定は NextConfig で別管理します。英語・トルコ語の画面テーマやアクセシビリティ確認は製品の範囲ですが、全体の検証済みを意味しません。

## 状況

公開製品の初期基盤と、実際の利用者・秘密情報を含まない隔離パイロットです。以前の候補ビルドと模擬試験は通過しています。最新版、イメージ公開、画面単位の検証、独立した安全性・人への便益の検証は未完了で、本番導入は確認していません。

## 関連リポジトリとモジュール

- [NextID-Core](https://github.com/human-centered-computing/nextopensource/tree/main/Core/NextID-Core)
- [NextRole](https://github.com/human-centered-computing/nextlife-framework/tree/main/NextRole)
- [NextConfig](https://github.com/human-centered-computing/nextconfig)
- [NextLife](https://github.com/human-centered-computing/nextlife-framework)
- [build and deployment notes](docs/BUILD.md)
- [NOTICE](NOTICE)

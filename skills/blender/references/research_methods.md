# Modeling method research — 調査から使える判断を残す

対象: 未知の題材、複数手法の比較、版差、既存recipeの失敗、Skillの知識拡張。
編集日: 2026-12-03 JST。本書は調査・記録の運用提案であり、Blender実行を必要としない。

## 1. 調べる問いを制作の判断に結び付ける

「木のGN tutorial」だけでなく、決めたいことを明らかにする。
例: 曲がった主枝を直接制御したいのか、樹冠内に枝を成長させたいのか。
一方を調べても他方の要求を満たすとは限らない。

候補を広げるべきときは、少なくとも別の構造を持つ方法も検討する。
例: 建物なら全mesh生成、authored kit配置、個別hero source + GN wrapper。
既知の低リスクな変更に調査件数・比較表・全域benchmarkを強制しない。

## 2. 一次資料を役割で選ぶ

| 知りたいこと | 先に見る資料 | その資料だけでは証明しないこと |
|---|---|---|
| node/APIの意味、入出力、版差 | 対象versionのBlender Manual / Python API / release notes | 良い見た目、性能、接続先hostでの動作 |
| 形の分解、制作順序、失敗と修正 | 制作者本人の制作記事、Blender Studio、元tutorial | 異なるasset・version・用途でも成功すること |
| 生成原理、制約、適用範囲 | 原著論文、著者のproject/source | Blender上の完成実装や導入済み機能 |
| code-mode / Agent Skillの設計 | 元repository、実際のSKILL/scripts、issueや作者の測定 | READMEの宣伝どおりの品質、許可、sandbox、性能 |

二次記事や動画一覧は探索の入口に使える。具体的な操作・効果の根拠は元資料で確認する。
動画を見ていないなら、タイトルから工程を再構成して「このtutorialの方法」と呼ばない。
視聴できた場合は該当timestampと、実際に見えた操作・結果を記録する。

このSkillの初期調査は [built world](modeling_built_world.md)、[nature](modeling_nature.md)、
[organic](modeling_organic.md)、[GN patterns](geometry_nodes_patterns.md)、[code authoring](codemode.md)
末尾のsourceから再開できる。検索結果の順位やsource数をquality scoreにしない。

## 3. 機能、設計案、観測結果を区別する

- **資料が述べる事実:** どの機能・制約を、どのversion・制作条件で説明しているか。
- **設計上の推論:** その機能から今回どの構成を選ぶか。他の選択肢を退ける理由は何か。
- **実際の観測:** どのhost/source/parameter/useで実行し、何を見た/測ったか。

検索が返した一次資料の具体的な本文は、確認できた狭い主張に使える。
その場合は「一次資料の検索本文を確認、ページ全文は未取得」と記す。
見出しだけ、アクセス不能、login壁、短い宣伝文だけなら、仕組みを検証済みにしない。

`latest` / `current` / `main` / `dev` は固定versionではない。
取得時の表示版を控え、異なる版のsocket名やAPIを一つの動作例へ混ぜない。
資料の取得日と機能の実装日、公開版と手元hostのversionを分ける。
exact APIが必要になったら対象versionで確認する。研究だけのためにhostを起動しない。

## 4. 手法を記録する最小単位

新たな判断を再利用できる場所へ統合する。次の項目を普通のMarkdownで短く書けばよい。
機械用schemaや全項目が揃うまでの登録待ちは必要ない。

1. **適用条件:** どんな対象・用途・変更意図に向くか。
2. **形状の正本:** curve、mesh、mask、skeleton、panel、module等。どれを保持し何を生成するか。
3. **構築の考え方:** 大形状から細部、接合、配置、変形の順と、各段が必要な理由。
4. **意味のあるcontrols:** 単位、守る寸法/接触/identity、例外指定。内部node係数の羅列にしない。
5. **失敗と切替:** 破綻の兆候、適用外の用途、別表現や手作業へ渡す条件。
6. **根拠と未確認:** URL、著者/公開版、確認日、具体的に支える主張、取得範囲。測定や実行はあればそのscope。

例: 「ケーブルの正本は中心線と断面。GNは太さ・端部・反復部品を担当。
ルート変更を維持したいときに向くが、これだけで壁を避ける経路探索は成立しない。
固定長のchain linkはpitchと端の余り処理を別に設計。Curve to Mesh / Resampleの機能資料を根拠とする設計案。
曲率限界・自己交差・実機性能は未検証。」

## 5. 保存先と知識の育て方

対象を選ぶ判断は [modeling_router.md](modeling_router.md)、共通GN意味論は
[geometry_nodes_patterns.md](geometry_nodes_patterns.md)、分野固有の方法は対応するfamily referenceへ。
モデル固有のsource、出自、実測parameter範囲、再利用記録は [knowledge.md](knowledge.md) のasset/method cardへ。
実装の決定理由や研究の限界はプロジェクトの `docs/RESEARCH.md` に短く残す。

既存ownerの誤った記述は修正し、重複ルールを積み増さない。
広く公開されたコードやassetを使う場合はexact source/licenseを確認する。
リンクしただけの調査と、ファイルをコピー/改変して配布する行為を区別する。

### 次の実制作で情報を深める

調査済みの手法でも、最初の実行は対象hostに対する新しい確認になる。
失敗したら未実行の一般論を増やすより、入力・適用範囲・表現上の問題を特定して該当記述へ戻す。
成功例一つを全モデルへの保証にしない。同一sourceの色違い・寸法違いは、独立した手法検証とも区別する。

調査だけの依頼は、出典とルートが追え、次の設計が具体的になったところで完了できる。
Blender実行、render、MCP導入、asset購入を調査完了の条件にしない。

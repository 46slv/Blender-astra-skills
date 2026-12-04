# Code mode — API 選択と Python authoring

API の選択、実行能力の不明点、反復する変更のまとめ方に迷ったときに読む。
code mode は、必要な API を調べ、意味のある操作をコードで組み立て、次の判断に必要な結果を返す考え方。
既存の実行経路を使い、個々の操作を大量の薄い tool に分割しない。

## 目次

- [目的とモード](#目的とモード)
- [API を選ぶ](#api-を選ぶ)
- [version と capability を確認する](#version-と-capability-を確認する)
- [操作の単位と ownership](#操作の単位と-ownership)
- [readback と完了の境界](#readback-と完了の境界)
- [一次資料と適用範囲](#一次資料と適用範囲)

## 目的とモード

まず依頼を分類する。途中でユーザーの目的が変わったら、必要なモードだけ切り替える。

| 依頼 | 進め方 | 返すもの |
|---|---|---|
| API 調査、方法比較、Skill 改善 | repo と一次資料を読む。Blender を起動・probe しない | 根拠、判断、適用範囲 |
| 後で使う Python / graph の作成 | host 非依存で記述し、必要な API と未確認前提を明示 | 未実行のコード・設計 |
| 現在の scene / graph の説明 | 既存の read-only channel で必要な状態を読む | 観測した事実と推測の区別 |
| scene の作成・変更 | 対象が確認できた既存の authorized channel で実行 | 要求された結果と編集可能な source |

研究や未実行コード作成を、接続確認・setup doctor・一時 scene 作成の理由にしない。
実行経路がない場合も、調査やコード作成は進められる。未実行を実機確認済みと報告しない。
scene 作業の接続、target identity、request/result、timeout の扱いは [runtime.md](runtime.md) を読む。
この参照は新しい MCP server、bridge、port、executor を要求しない。
ケースの一括実行・readback・成果物ハッシュ・JSON判定は [batch_execution.md](batch_execution.md)
の `run(bpy, scene, out, check)` 契約を使う。既存 runtime を再利用し、実行と調査を混同しない。

## API を選ぶ

残したい編集手段から representation を選び、その操作に合う API を使う。

| 操作 | 第一候補 | 判断の要点 |
|---|---|---|
| Object / datablock の生成・link、transform、material、modifier、node link | `bpy.data` / RNA | 対象を明示できる。active selection に依存する手順を減らす |
| 頂点・面配列が決まった mesh の生成 | Mesh data API | 一括構築しやすい。逐次 topology 編集が必要なら BMesh |
| split / extrude / dissolve / bevel 等の topology 編集 | `bmesh` / `bmesh.ops` | standalone と Edit Mode の ownership・writeback を区別する |
| 反復、variation、連動寸法、scatter、再利用する配置 | Geometry Nodes を data API で author | source と parameter を残す。GN は Python から作成・編集できる |
| import / export、render、適切な組込 tool | `bpy.ops` | operator ごとの context と実際の結果を確認する |
| sculpt、視覚的 selection、自由形状の調整 | native UI と必要な Python 補助 | code-first を理由に弱い形状表現へ置き換えない |

`bpy.data` と GN は二者択一ではない。Python で GN graph を author し、Blender 上の control を残せる。
普通の mesh、curve、modifier が簡潔な場合はそれを使う。GN の使用率を目標にしない。
GN / field / instance、assembly、material の具体例は [authoring.md](authoring.md) を参照する。

`bpy.ops` は context を使い、`poll` が失敗する場合がある。返り値は主に終了状態で、成果物そのものではない。
必要な scene / view layer / object / selection / mode / editor を対象 operator に合わせて明示する。
context override を推測で重ねたり、operator を通すために無関係な scene 状態を初期化したりしない。
data API も破壊的変更は可能なので、API の選択を ownership や安全性の代用にしない。

BMesh は Python 所有の一時 mesh と、Blender が所有する Edit Mode mesh を区別する。
前者は結果を mesh datablock へ書き戻し、不要になった一時 BMesh を解放する。
後者は edit mesh 用の update を使い、Blender 所有データを一時 BMesh と同じ扱いで解放しない。
Edit Mode 中の `obj.data` を、現在の edit mesh と同期済みと決めつけない。

## version と capability を確認する

必要な操作を左右する不明点だけ調べる。全 RNA や全 node catalog を毎回取得しない。

- **host:** 実際に公開された tool/schema、対象環境、code/result の渡し方、namespace の持続性。
- **Blender:** 実際の version/build、GUI/background、対象 file/scene/mode、必要な operator/add-on。
- **対象 data:** object/datablock の identity、users、shared/linked 状態、編集する範囲。
- **graph:** tree/node type、mode/data type、socket identifier・direction・type・availability、input mapping。

scene 作業では、既存 channel の結果から対象を特定し、必要なら `bpy.app` の version/build 等を読む。
文書の API、repo にある helper、過去の実機報告だけでは、現在の host での利用可能性は確定しない。
version が違う場合は対応する公式資料と実際の API を照合し、必要な箇所だけ調整する。

GN では静的な index や資料を候補選定に使い、接続先は実際の node/socket から解決する。
node の `mode` / `data_type` を設定してから、使う socket を調べる。label や配列 index だけで結線しない。
socket の形や default 値の有無だけから field capability を断定しない。必要なら消費側の評価結果を見る。
group interface と modifier input の対応も確認する。version 固有の input 更新は既存 `gn.py` と authoring 参照を使う。

独立した候補調査は一度にまとめてよい。同じ live scene を複数の writer で同時変更しない。
一時 node tree を作る probe も mutation。Explain では既存 graph / RNA の read を使う。
作成・変更が許可された作業で、不明点を解消する必要があるときだけ scoped temporary probe を使う。
接続 discovery と result wrapping は host の責務。通常の host Python だけでは別 process の open scene は読めない。

## 操作の単位と ownership

一つの操作を「棚の寸法を更新」「lamp の関節を追加」「対象 material を調整」など結果の単位にする。
その中で複数の API call、loop、計算をまとめる。固定の行数や node 数で細分化しない。
対象解決、望む値、変更、短い結果が普通の Python で理解できれば、新しい DSL/schema は要らない。

- 既存 data は user-owned と扱い、recipe の都合で world、camera、object、collection を reset/delete しない。
- 更新する生成物は namespace/ownership key と、type・parent/collection・現在の identity を合わせて解決する。
- 読みやすい name は保持するが、同名だけを所有証明にしない。予期しない衝突は対象を再確認する。
- 再実行がありうる処理は「目標値に設定」を優先する。scale の累積や modifier/link の重複追加を避ける。
- shared mesh/material/node group の users を確認し、局所変更なら必要に応じて copy する。
- 再現性が要求される生成では random seed を明示する。毎回の再生成を唯一の編集方法にしない。
- 広い置換では別 candidate を作って確認後に採用する方法も使える。小変更へ一律に要求しない。

Python の例外より前の変更は残り得る。現在の状態を見て失敗部分を修復するか、保存済み candidate へ戻る。
timeout だけで未実行と判断しない。既存 channel の同じ request/result を照会し、build 全体を盲目的に再送しない。
詳細は runtime 参照に戻る。atomicity、rollback、exactly-once があると仮定しない。

curve、modifier、instance、node group、driver、pivot、parameter 名/単位、source script を必要に応じて残す。
agent の扱いやすさだけを理由に apply、realize、bake、evaluated mesh への置換を行わない。
consumer が必要とする export は derived copy に分け、authoring source の control を保つ。

## readback と完了の境界

残る不明点を解く最小の観測を選ぶ。一般的な全項目検査を毎回追加しない。

| 確かめたいこと | 有効な readback |
|---|---|
| 値や graph を変更できたか | 対象の実値、interface/input mapping、実際の link endpoint |
| GN が要求した配置を作ったか | evaluated result の寸法・間隔・接地・instance 配置 |
| 形状や見た目が要求に合うか | 目的に合う viewport/render。必要なら close-up や別方向 |
| 編集可能な成果物が保存されたか | 保存先と、重要な geometry/control が残る candidate |
| export が consumer に使えるか | 要求 format の内容、または必要な範囲の fresh import |

node 数や transport 成功は、要求した形状・配置の証拠にはならない。
source、evaluated scene、exported artifact は別の対象。それぞれについて観測した範囲だけ報告する。
画像を見ていない場合は視覚確認済みとしない。未実行 script は未実行として渡す。
render-only や research-only に export、毎段階の全方向 render、benchmark を付け加えない。

## 一次資料と適用範囲

確認日: **2026-12-03 JST**。下表の版は参照文書の版であり、現在の対象 host の version ではない。
この整理は資料と repo の読解に基づく。Blender 起動・実機検証・新規コード流用は行っていない。

| 一次資料 | 参照版・日付 | 支える主張 |
|---|---|---|
| [Blender API Overview](https://docs.blender.org/api/main/info_overview.html) | `main` | embedded Python と Blender data の直接操作 |
| [Using Operators](https://docs.blender.org/api/5.0/info_gotchas_operators.html) | 5.0 | context / poll と operator 返り値の制約 |
| [BMesh](https://docs.blender.org/api/current/bmesh.html) / [Modes and Mesh Access](https://docs.blender.org/api/dev/info_gotchas_meshes.html) | `current` / `dev` | BMesh ownership、writeback、Edit Mode と mesh data の差 |
| [NodeSocket](https://docs.blender.org/api/current/bpy.types.NodeSocket.html?highlight=hide) | `current` | identifier、direction、availability、表示形状と構造の違い |
| [NodeTreeInterface](https://docs.blender.org/api/5.4/bpy.types.NodeTreeInterface.html) | 5.4 | group interface の socket/panel 宣言 |
| [Application Data](https://docs.blender.org/api/5.4/bpy.app.html) | 5.4 | version/build/background の取得項目 |
| [NodeCue Skill](https://github.com/nodecue/blender-node-skills/blob/main/skills/geometry-nodes/SKILL.md) | v0.7 / archived 2026-10 | runtime identity、必要時参照、host と Skill の責務分離 |
| [Cloudflare Code Mode](https://blog.cloudflare.com/code-mode-mcp/) | Matt Carey, 2026-02-20 | API discovery、コードでの call 合成、返却情報の絞り込み |

Blender 公式 API は検索経由で該当一次本文を確認したが、直接 page open は取得不能だった。
`main` / `current` や 5.4 の記載から最新 stable version・対象 host 対応を推定しない。
Cloudflare の sandbox、権限境界、token 削減率を Blender の実行保証へ転用しない。
NodeCue の保守状況と限定的な比較結果は [元プロジェクトのprior art](https://github.com/46slv/Blender-astra-skills/blob/main/docs/PRIOR_ART.md) を参照する。

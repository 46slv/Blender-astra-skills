# Blender Astra Skill

AstraがBlenderのモデリング方法を調べて選び、実制作では同じ状態を見ながら操作・比較・修正を続けるためのSkill。
既存の制作機能はBlender 5.2.1で制作、画像比較、GN変更、保存後の再読込まで実行済みです。
完成済みの固定Skillとはせず、実制作で役立った方法・知識・Assetを蓄積して育てます。

**入口: [skills/blender/SKILL.md](skills/blender/SKILL.md)**

## Blender Code Mode

Skill名は **`blender-codemode`**。既存の制作機能と分野別ルーティングに、
`davinci-codemode`と同じ「Pythonケース → 実測チェック → 成果物とJSON判定」を追加しました。
既存パス `skills/blender` はそのまま利用できます。

```python
def run(bpy, scene, out, check):
    # 対象を変更し、実際の値・評価後の形状をcheckで確認する。
    # out配下に成果物を保存し、そのPathのリストを返す。
    ...
```

既存セッションなら、ひとつの呼出しでケースを実行できます。

```sh
python skills/blender/scripts/run.py /task/case.py \
  --session /task/live --expect-file /task/source.blend --out /task/runs/new-run
```

`result.json`にチェックの実値・期待値・判定、Blenderの版、ケースのハッシュ、
成果物の絶対パス・サイズ・SHA-256を記録します。待機がタイムアウトした場合は
`python skills/blender/scripts/run.py --result --out /task/runs/new-run`で同じ実行を確認します。
自動再実行はしません。詳細は[一括実行の手順](skills/blender/references/batch_execution.md)。

**2026-12-04の追加分はBlenderを起動せず制作しました。** 通常Pythonで8件の
結果記録・対象照合・成果物検査・タイムアウト後の照会を確認しています。
[GN寸法変更の例](skills/blender/examples/codemode_box.py)は構文確認までで、
実際のノード評価・保存・見た目は未実機検証です。SkillのインストールとBlenderへの接続は別です。

## 調査とモデリング方法の選択

調査・説明・未実行コードの作成は、Blenderを起動せず進められます。
対象名だけでなく、接写か遠景か、後で何を変更するか、どう動くか、何を守るかから必要な参照へ進みます。

| 必要な判断 | 参照 |
|---|---|
| 表現・作り方・分野を選ぶ | [Modeling router](skills/blender/references/modeling_router.md) |
| GNの入力、field/domain、instance、配置、反復 | [Geometry Nodes patterns](skills/blender/references/geometry_nodes_patterns.md) |
| 建築・街・家具・製品・配管・modular kit | [Built world](skills/blender/references/modeling_built_world.md) |
| 地形・岩・木・草 | [Nature](skills/blender/references/modeling_nature.md) |
| 人物・髪・毛皮・布 | [Organic](skills/blender/references/modeling_organic.md) |
| bpy / BMesh / GN / operatorsの使い分け | [Code mode](skills/blender/references/codemode.md) |
| 未知の対象を調査して判断を残す | [Method research](skills/blender/references/research_methods.md) |

**2026-12-03追加分は一次資料に基づく設計案で、Blenderでの新たな動作検証はしていません。**
各資料に出典、確認した機能、推論、適用条件、失敗時の切替、取得範囲を記載しています。
以下の実制作画像・実測記録は既存機能の証拠であり、新しい全recipeの実行証拠ではありません。

![実際に制作した編集可能なランプ](artifacts/lamp.png)

## できること

- 追加アドオン・MCP・外部サービスなしで、専用Blenderへ短いPython編集を継続実行。
- 画像中の一点を、評価後の部品・3D位置・法線へ対応付ける。GNインスタンスにも対応。
- カメラのずれと形状のずれを分け、対応点と少数の編集パラメータから補正。
- 部品の見通しを比較し、隠れた細部を確認しやすい視点を選択。
- GNの実際のソケット/APIを調べ、段数・寸法などの意味のある入力を変更。
- 関節、曲線、シェル、インスタンス、生成ソースを保持した成果物を保存。
- 既存Asset・generator・methodを確認し、再利用・改良した成果を次の制作へ残す。

## 実運用するAsset Library

[標準Blender Library](skills/blender/assets/library)に、可動ランプ、可変棚、
棚と放射状ボルトのGN generator、5種のMaterialを収録しています。
4 catalog・9 Assetそれぞれにpreview、用途と制約、出典、版を持たせました。
外部取得物のライセンス・依存ファイル・公開可否も含む
[発見・取り込み・蓄積の方法](skills/blender/references/assets.md)をSkillから参照できます。

![Libraryだけから別シーンへ再利用したランプ・棚・Material](artifacts/asset-reuse.png)

この画像はLibraryからappendした別シーンです。ランプの独立コピー、関節変更、
棚の寸法・段数変更、GN単体とMaterialの再利用、保存後の再読込を確認しました。
Libraryは約615 KBで、元の制作シーンや外部ファイルに依存しません。
このAsset制作ではBlender設定の永続保存は行っていません。

## 構造から探し、制作経験を残す

Libraryの実体とは別に、9 Assetの意味情報と2 Methodを小さな知識カードとして
持たせました。Skill本文は探し方・理解・再利用・学習の方法を担当し、増える情報は
各Libraryの `knowledge/*.json` に保存します。今後のproject/private Libraryも
明示したrootから検索でき、公開用のSkillへ個人資産を混ぜる必要はありません。

```text
python skills/blender/scripts/knowledge.py "支柱 横板 段数 間隔" --full
```

名前を知らなくても部品・関係・用途から候補を探し、知識カードの制約と根拠を読み、
元ファイルの版を確認してappendできます。検索は軽量な語句照合で、意味の一致を
保証するものではありません。使って分かった構造・失敗・有効な変更をカードへ戻し、
共通原理が次の制作に役立つときにMethodや既存generatorの拡張へ育てます。
[実際の使い方と学習手順](skills/blender/references/knowledge.md)を参照してください。

![構造検索から既存棚を再利用した低い展示台と高いラック](artifacts/knowledge-reuse.png)

この2点は同じ既存GNを別々にappendしたものです。新しいローカルLibraryへのAsset保存、
知識の追記、再検索、保存後の再読込・独立編集まで実行しました。棚板の重なる条件も
実測してMethodへ戻しています。再現は `experiments/learn_and_reuse.py` のbuildと
`--reopen`、検索・更新の確認は `python experiments/check_knowledge.py`。

## 使う

このリポジトリ内ではAGENTS.mdからSkillへ案内されます。ほかの作業で使う場合は
`skills/blender` フォルダを利用環境のSkillディレクトリへ配置するか、入口のパスを指定して読ませてください。
既存Skillを上書きする自動インストーラや、ホスト固有の設定変更は含めていません。

起動・実行コマンドは [runtime.md](skills/blender/references/runtime.md)。
Blender内の機能はbpy/NumPyを使い、画像比較だけはホストPythonのPillow/NumPyを使います。

## 試せる成果物

- [編集可能な .blend](artifacts/blender-skill-examples.blend): 可動ランプと可変棚、生成ソース、接写カメラ。
- [参照との差・修正前](artifacts/reference-before.png) / [修正後](artifacts/reference-after.png)
- [見通しから選んだ電球の接写](artifacts/detail.png)
- [GN変更後の棚](artifacts/shelf.png)
- [実行結果](artifacts/evidence.json) / [判断と限界](docs/RESEARCH.md)

再現する場合はリポジトリrootから新規セッションを起動し、`experiments/run_examples.py`
を実行します。例えばセッションを `.work/reproduction/live` にすると、出力は
`.work/reproduction/blender-skill-examples.blend` です。同梱の成果物は上書きしません。
その後、保存ファイルを再読込して `experiments/readback.py` を実行できます。

公開用の .blend は約185 KBです。自作の2シーンと生成ソースを含み、個人的な参照画像・
外部アセット・ローカルの閲覧履歴を含まない形へ整理し、再読込とGN編集を再確認しました。

## 限界

これは画像一枚から何でも復元する仕組みではありません。対応点や意味のある編集変数は
Astraが選びます。検証は既知の合成参照による補正、製品形状、GN棚が中心で、
実写の自動対応、透明体、未知の裏側、制作水準の人体・リギング、他のBlenderバージョンは未検証です。

NodeCueのMITライセンス付きノードプローブを再利用しています。
[出典・固定commit・ライセンス](skills/blender/scripts/vendor/PROVENANCE.md)を同梱しています。

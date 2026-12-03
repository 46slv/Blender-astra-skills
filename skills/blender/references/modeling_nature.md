# 地形・岩・植物のモデリング判断

対象: terrain、rocks、trees、grass、foliage、vines。
状態: **SYNTHESIS（資料に基づく設計案） / Blender未実行**。確認日: 2026-12-03 JST。
各recipeは構築候補であり、実機で再現・転用済みの手順ではない。
出典で確認できた機能を `[Sx]` で示し、その機能をどう組み合わせるかは設計判断として記す。

目次: 1. ルーティング / 2. 形状の正本 / 3. 地形 / 4. 岩 / 5. 植物 / 6. 具体例 / 7. 出典

用途・consumerからの入口は [modeling_router.md](modeling_router.md)。
field、mask、stable ID、instancesの共通設計は [geometry_nodes_patterns.md](geometry_nodes_patterns.md) を使い、ここでは自然物の判断に絞る。

## 1. ルーティング判断

| 主な変更意図 | 表現の第一候補 | 表現を切り替える条件 |
|---|---|---|
| 丘・谷・山稜の標高と位置 | authored terrain / grid + height field | 同一XYに上下の面が必要な洞窟・張り出しはfull mesh / volumeへ |
| 地層・破面・特定の岩の輪郭 | sculpt / authored mesh + procedural variation | 特徴的な割れ方をnoiseで合わせにくければsourceを直接編集 |
| 多数の石・草・木の配置 | source asset群 + distribution rules | 個別の接触・構図が支配的ならmanual anchorsを併用 |
| 幹・枝・蔦の走行 | authored curves + profile / taper | 特定の枝配置より樹冠内の分岐構造が主題なら骨格generatorを検討 |
| 葉・花・草の反復 | leaf / tuft source + local placement | 遠景と近景で必要な単位が違えばsourceやdetail量を分ける |

「自然物だからrandom」にしない。まず輪郭、方向性、層、成長領域、接触のうち何がその物体を特徴付けるかを選ぶ。
物理的な侵食・成長が要件でない場合、見た目を制御しやすい近似を選んでよい。ただし物理再現と説明しない。

## 2. 形状の正本とGN担当

| 対象 | 編集可能な正本 | GNに担当させる関係 |
|---|---|---|
| Terrain | 大きな標高、稜線/谷、領域mask、必要なら手作業mesh | resolution、局所変位、配置用mask、source assetの分布 |
| Rock | 大形状・主要破面・材質境界を持つsourceまたは小さなgenerator | variant選択、変形、scale、姿勢、接地 |
| Tree / vine | trunk / branch hierarchy、centerline、太さprofile | sweep、taper、器官の配置、局所variation |
| Grass / foliage | blade / leaf / flower / tuftのsourceと取付方向 | tuft内の反復、群落密度、環境への配置 |

同じ形状を繰り返す場合はsource参照を保持できる。[S2]
この機能から、source geometryと分布ruleを別々に修正可能な構成を選ぶ。
岩のsculpt、枝の走行、葉の形をよい手作業sourceから作り、その周囲だけGN化してよい。

## 3. Terrain recipe — 標高の構造から表面へ

### 構築の考え方

1. 地域の広がり、観察距離、稜線・谷・平地の位置を決める。
2. 単一height fieldで足りるかを判定し、overhangが本体なら先にmesh/volumeへ移る。
3. 大きな形状をauthored mesh、curve由来の制御、低周波field等で作る。
4. 中形状と小変位を局所maskで足す。細部を足す前に大きな輪郭を見直す。
5. 最後に斜面・標高・道路・水際等の領域を岩/植物の配置へ渡す。

Set Positionはpoint位置を変更し、SelectionとOffsetを受け取る。[S3]
これはfieldによる地形変位を組む機能上の根拠であり、侵食や地質を解く機能の根拠ではない。
volumeを採る場合、表面はthresholdとvoxel解像度で決まる。[S4]

### 意味controls

- 地域幅、標高range、山稜/谷の位置、起伏の大きさと間隔。
- 平地・崖・水際等の領域、細部強度、必要な局所解像度。
- 配置に使う領域maskと、形状そのものを変えるmaskを区別する。

### 失敗兆候 → 表現切替

| 兆候 | 戻る判断 |
|---|---|
| 全体が均質にざらつき、地形の構造が読めない | detailを止め、山稜・谷・大きな面へ戻る |
| 細かい変位が尖る・欠ける | mesh解像度と変位の周波数を合わせる |
| 洞窟や張り出しを無理に押し込んで面が重なる | height fieldを離れ、mesh/volumeにする |
| volume化で穴や薄い部分が消える | voxel size / thresholdを見直し、必要ならmesh sourceを残す |

### その用途の検証案

制作時には、遠景の輪郭と中景の稜線/谷を先に見る。崖の下・薄い部分だけ局所確認する。
高さや地域幅を変える用途なら、その変更で地形と配置領域がどう追従するかを見る。
細部が最終の見え方に寄与しなければ、解像度を増やす理由にしない。

## 4. Rock recipe — 岩の族を作り、variantを配置する

### 構築の考え方

1. 丸石、層状、角張った破面、深い割れ目など、sourceの形の族を選ぶ。
2. 長短軸と主な面で大形状を作る。hero rockならreference固有の輪郭を優先する。
3. 層や割れ目の方向を決め、中形状、その後に小変位を加える。
4. 同じsourceの伸長・scaleだけで足りるか、異なるsourceを複数持つかを決める。
5. ground contact、向き、部分的な埋まり、配置領域を制御する。

位置の変更とvolumeからの表面化はそれぞれ可能だが、望む破面や地質的形状になるかは設計側の責任。[S3][S4]
source参照による多数配置はInstance on Pointsの用途に合う。[S2]

### 意味controls

- 長短軸比、主要破面の向き、層間隔、角の丸さ、割れ目の幅、detail scale。
- 配置側は大きさの分布、支持面への埋まり、heading、source variant。
- seedは同じ設計内の微差に使い、形の種類をseedだけで管理しない。

### 失敗兆候 → 表現切替

- sphereにnoiseを重ねても似た丸い塊にしかならない → base silhouetteと主要破面を変更する。
- 高品質sourceをgeneric generatorに置き換えると特徴が失われる → sourceを残し、配置/variationだけGN化する。
- 点同士は離れているのに大きな岩が交差する → 点間距離とasset footprintを別に扱う。Poisson Diskが制限するのは点間距離。[S1]
- 地面に接して見えても浮いている → assetの原点と接触部を分け、姿勢と埋まりを確認する。

### その用途の検証案

neutralな見え方で主な面と輪郭を確認し、材質だけで形を成立させていないかを見る。
variantを並べるなら、同じ族として読めることと重複が目立たないことを確認する。
接地・洞窟内・大きなscale差など、実際に使う条件だけを局所確認する。

## 5. Vegetation recipe — 骨格、断面、器官、群落を分ける

### 構築の考え方

1. 特定の幹線/蔦の走行が重要ならauthored curveを選ぶ。
2. treeはtrunk / branch hierarchyと樹冠silhouetteを先に作る。
3. centerlineに断面と太さ/taperを与える。Curve to Meshはprofileをcurveに沿って展開できる。[S5]
4. 葉・花を生やす範囲、取付位置、tangentと局所frame、world方向に対する姿勢を決める。
5. sourceの葉やtuftを配置し、植物内のvariationと地面上の分布を別に調整する。

樹冠から分岐構造を生成したい場合はspace-colonization型を候補にできる。
原著では樹冠内のattraction pointsから骨格を成長させ、後段で断面と葉等を加える。[S6]
これは表現選択の参考であり、GNでの実装や性能を検証した証拠ではない。

### 意味controls

- 樹高、樹冠幅/形、最下枝の高さ、枝次数、branch length / taper、葉が付く領域。
- 葉の向き/大きさ、tuft内密度、tuft同士の密度、species variant。
- 葉を増やすcontrolと枝を増やすcontrolを分離する。

### 失敗兆候 → 表現切替

- 葉の密度を上げても樹形が合わない → 幹/枝の骨格へ戻る。
- 全ての葉が同方向、幹の表面まで均等に葉が付く → organ placementの範囲とframeを修正する。
- 別々の枝をsweepしただけで接合部が重なる → 連続surfaceが必要か判定し、接合/retopoを別工程にする。
- 地面の傾斜へ幹が過剰に倒れる → 植物の成長方向とsurface normalを別に扱う。
- 強く垂れ下がる樹形が骨格algorithmに合わない → authored branchesや別生成法へ移る。原著にもこの樹形の限界がある。[S6]

### その用途の検証案

葉を隠して幹・枝・樹冠の骨格を確認し、葉を戻して密度と負の空間を見る。
close-upでは枝の接合と葉の取付、環境内では接地とsize分布を確認する。
treeの形状を変える用途なら、樹高/樹冠幅に対して葉だけが取り残されないかを見る。

## 6. 具体例 — 道路沿いの草地と小岩

道路の余白を保ちたい斜面なら、terrain source、道路のexclusion領域、grass tuft、rock sourceを分ける。
まずterrainと道路の大形状を決め、草はtuft単位、小岩は複数sourceで配置する。
草の向きはsurfaceに合わせる量を選び、小岩は足元と埋まりを確認する。
密度を増やす前に、道路縁の読みやすさと大きな空白を整える。
この設計は[S1][S2][S3]の機能からのSYNTHESISであり、実行済みsceneではない。

## 7. 出典と適用限界

全資料は2026-12-03に**一次資料の検索本文を確認**。全文取得は不能だったため全文閲覧済みと扱わない。
動画は手順根拠に使っていない。以下の版は取得ページの表示であり、ユーザーの対象versionや現行releaseを表さない。

| ID | URL / 観測版 | 具体的に支える事実 |
|---|---|---|
| S1 | [Distribute Points on Faces](https://docs.blender.org/manual/en/4.5/modeling/geometry_nodes/point/distribute_points_on_faces.html) / 4.5 LTS | face上の分布、Poisson点間距離、属性転送、残る点のID、normal由来rotation |
| S2 | [Instance on Points](https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/instances/instance_on_points.html) / latest URL、表示5.3 | source geometry参照のinstance配置、point属性とidの引継ぎ |
| S3 | [Set Position](https://docs.blender.org/manual/en/4.5/modeling/geometry_nodes/geometry/write/set_position.html) / 4.5 LTS | point / instance originの位置変更、SelectionとOffset |
| S4 | [Volume to Mesh](https://docs.blender.org/manual/en/4.5/modeling/geometry_nodes/volume/operations/volume_to_mesh.html) / 4.5 LTS | thresholdによる表面、voxel解像度、adaptivity |
| S5 | [Curve to Mesh](https://docs.blender.org/manual/en/4.5/modeling/geometry_nodes/curve/operations/curve_to_mesh.html) / 4.5 LTS | profile sweep、profile scale、属性転送、profileなしはedge chain |
| S6 | [Modeling Trees with a Space Colonization Algorithm](https://algorithmicbotany.org/papers/colonization.egwnp2007.pdf) / Runions, Lane, Prusinkiewicz, 2007、pp.2–5相当の抽出 | 樹冠とattraction pointsによる骨格、成長bias、断面/器官の後段処理、強い垂下樹形の限界 |

exact node/socket、対象versionの挙動、速度、parameter rangeは実行タスクで必要になった範囲を確認する。
この文書のrecipeを実行成功や全形状への適用保証へ昇格させない。

# Built-world modeling routes

**調査日: 2026-12-03。** 一次資料を踏まえた設計案であり、この調査ではBlenderを実行していない。各節の「資料で確認」は出典が支える機能・方式、「構築案」はそこから組み立てた未実行の制作提案とする。ノード名は処理の候補であり、ソケットや版互換性を保証する配線図ではない。

対象全体の選び方は [modeling_router.md](modeling_router.md)、field/domain、instance、座標系、sampling等の共通判断は [geometry_nodes_patterns.md](geometry_nodes_patterns.md) を読む。実装時の版/API確認と組立frameは [authoring.md](authoring.md) に従う。本書は各対象の編集原本、GNの担当、破綻時の切替を選ぶために使う。

## Contents

- [Router](#router): 入力表現とGNの担当
- [Buildings](#buildings): 建物、窓、屋根、階段
- [Cities](#cities): 道路、街区、街並み
- [Furniture](#furniture): 棚、机、椅子、収納、反復部材
- [Products](#products): 筐体、回転体、ハードサーフェス
- [Cables](#cables): ケーブル、配管、手すり、モール
- [Layouts](#layouts): 床、壁kit、フェンス、室内配置
- [Sources](#sources): claim、版、取得範囲

## Router

| 依頼の中心 | 形状の正本にする候補 | GNに担当させる関係 | 最初から併用してよい手段 |
|---|---|---|---|
| 建物の幅・階数・窓割り | footprint / coarse mass / facade cells | 階・壁面分類、割付、module配置 | mesh編集、手作り窓・屋根 |
| 道路が読める街 | road graph / parcels / zoning fields | 敷地内の建物、沿道props、variation | 手描き道路、GIS、layout solver |
| 家具の寸法variation | 部材寸法、局所座標、内部空間 | 板・支柱の組立、棚段数、金具 | mesh、Bevel、曲げframe用curve |
| 製品の主要surface | body mesh / profile / feature anchors | 穴・panel・fastenerの反復 | subdivision、Screw、Boolean、Bevel |
| 線状の物体 | guide curve / edge graph + profile | sweep、支持具、接続部、束 | Curve編集、joint mesh、rig/simulation |
| module配置 | plan/grid、cell types、接続条件 | 部品選択、transform、境界処理 | 手動layout、制約solver、shader |

同じasset名でも近景の一品物と遠景の多数配置ではrouteを変える。まず「直接編集したいもの」「反復するもの」「変えても保つ寸法・接続」「動く部分」を決める。単純なArray、Curve bevel、既存meshで目的を満たせるならそこで止める。部品を全部GN内部で再作成することを目標にしない。

## Buildings

同じ建築語彙で複数棟・階数・幅・外装を変える場合に使う。固有建築のhero surfaceは手作りにし、反復部だけGNへ渡してよい。

**資料で確認:** CGA研究はmass→facade→detail、局所的な軸/サイズ、固定寸法と相対寸法、遮蔽/snap条件を扱う[BW01]。Buildify作者は入力面と部品collectionを組み合わせた建築生成を説明する[BW02]。CGAの算法がBlenderに標準搭載されているという意味ではない。

### 正本と担当

- 平面から立ち上げる建物はfootprint、張り出し・段差を直接変えたい建物はcoarse massを正本にする。
- GNはground/middle/top、street-facing、roof、corner、openingの意味を保ち、壁面内のcellへmoduleを割り当てる。

### 構築案

1. massのsilhouetteと主要な高さを先に決め、壁・屋根・地上階を区別する。高さ/法線で分類しにくい場所は手動selectionを許す。
2. 各facadeへ水平・鉛直・法線の局所frameを持たせる。回転壁をworld X/Yだけで分類しない。
3. 窓・柱の固定寸法と伸縮可能な壁余白を分ける。個数を決めた後、残余長を端/両側/fillerへ配る。ゼロ個になる短い壁も扱う。
4. cell種別とtransformからwindow/blank/door/cornerをinstance配置する。屋根、階間帯、開口、装飾は別の処理にする。
5. weld/Boolean/個別deformが必要な範囲だけ実体化し、代表moduleの仕上げは共有する。閉solidが必要なら底面・開口の閉じ方を明示する[BW03]。

**Semantic controls:** story height/count、bay pitch、corner/end policy、ground-floor rule、roof type、module sets、street-facing override、style seed、detail tier。

### 失敗兆候と切替

- 窓が角や隣接wallを貫く、玄関が空中に現れる → random追加を止め、意味分類とocclusion/除外領域を直す。局所例外はoverrideにする。
- 幅を変えると窓枠まで伸びる、例外分岐が増え続ける → 固定module＋可変fillerへ分ける。固有建築なら手作りfacadeへ切り替える。
- module改名で種類が入れ替わる → collectionの並びを永続ID扱いしない。子の名前順という仕様を考慮する[BW04]。

### 用途別の検証提案

- **静止/遠景:** silhouette、階帯、道路との接続を主画角で見る。小さな窓detailはshaderとの比較で必要性を判断する。
- **近景/動画:** corner、窓の返し、屋根接合を斜めから見る。出現animationはstyle seedと可視性を分け、分割数変更時の部品ID/topologyを確認する。

## Cities

skylineだけなら分布/高さで始める。俯瞰や移動shotで道路が読めるなら、建物のrandom配置より先にstreet connectivityとparcelを決める。

**資料で確認:** 都市生成研究はmap→road network→lots→buildingsを分け、global goalsとlocal constraintsを扱う[BW05]。別研究では方向fieldとstreet graphの直接編集を併用する[BW06]。これらはlayoutとgeometryを分ける根拠であり、GN用完成graphではない。

### 正本と担当

- road graph、parcel polygons、frontage方向、zoning/高さ制御を正本にする。少ない街区なら道路を手描きしてよい。
- GNは敷地から建物familyを展開し、街灯・標識・植栽などの沿道反復と街区ごとのvariationを担当する。

### 構築案

1. 撮影範囲、landmark、主道路を決める。道幅、高低差、橋、交差点、行止まりをラベル化する。
2. 道路の占有域とsetbackを引いてparcelを用意し、建物の入口/正面が向く方向を持たせる。
3. 住宅・店舗・塔など相関するfamily presetをparcelへ割り当て、その範囲内で高さ・幅・外装を変える。
4. 街区→建物→facade→部品の階層を保つ。沿道propsはcurve上の配置点から生成し、交差点・入口を除外する。
5. hero交差点と撮影で通る区間はmanual overrideで固定する。道路solverの開発を小さな背景制作の前提にしない。

**Semantic controls:** road class/width、parcel、setback、frontage、zoning、building family、landmark override、district seed、detail tier。

### 失敗兆候と切替

- 建物が敷地を越える、道路が孤立する、交差点にpropsが乗る → scatter densityで調整せず、layoutの接続・境界・除外を直す。
- 幅/奥行/高さを独立randomizeして無秩序になる → family内の相関と街区の規則へ戻す。
- 経路探索や区画の整合が大半を占める → 専用data/solverまたは手動layoutで解き、確定した配置をGNへ渡す。

### 用途別の検証提案

- **静止/遠景:** 俯瞰で主道路とparcel境界を読む。街の規模感、landmark、建物の接地を確認する。
- **近景/動画:** カメラ経路の交差点と入口を優先する。detail切替は反射・影・popも見る。frame間で建物の種類/IDが不意に変わらないことを確認する。

## Furniture

棚・机・パレット・収納など、寸法と部材関係を保ってvariationを作る場合に使う。彫刻的な椅子やsoft upholsteryは、主要形状をmesh/curve/sculptで作るrouteも選ぶ。

**資料で確認:** maintainerの家具実装はresource/modelとassembly、外側寸法と内側空間を分離する[BW07]。棚の作者実装には外部handles、棚数、板厚、余白、book collectionがある[BW08]。Infinigen IndoorsはGN、modifier、mesh操作と必要なsimulationを組み合わせる[BW09]。

### 正本と担当

- 外寸、板厚、部材の局所frame、接合面、free spaceを正本にする。X/Y/Zの幅・奥行・高さ規約を全moduleで揃える。
- GNは板/支柱/slatの生成と配置、棚の分割、取手・脚端・小物の配置を担当する。固有の座面や装飾部品はsource meshにしてよい。

### 構築案

1. 棚ならside/top/bottom/back/shelf、机ならtop/legs/bracesへ分解する。部材の寸法と接合位置を先に決める。
2. 外寸を変更しても板厚・金具径・ベベル幅まで同率scaleしない。単純な両側板なら `inner_width = outer_width - 2 * side_thickness` を使い、継手に応じて式を変える。
3. 内部高Hへ厚さtの棚をn枚置く単純系では、等しい空き高を `(H - n*t)/(n+1)` とする。負値、最小余白、上下だけ異なるgapを扱う。
4. 基本部材を寸法/位置から生成し、共通金具はinstance配置する。曲げ木やpipe frameは[Cables](#cables)のpath/profileへ送る。
5. Bevel等で仕上げ、扉・引出しは独立pivotとtransformを残す。寸法variation、傷、物の散乱、開閉量を別controlにする。

**Semantic controls:** outer dimensions、board thickness/material、join style、shelf/divider count、clearance/setback、hardware refs、hinge side、opening amount、variation seed。

### 失敗兆候と切替

- 棚が貫通する、内寸が負になる、扉がframeに当たる → free spaceを部材厚から導出し直す。全体scaleで帳尻を合わせない。
- 1つの椅子の曲面を作るため大量の座標式が必要 → seat/backはmesh/subdivisionへ、GNは脚・slat・寸法variationへ絞る。
- 柔らかい物の接触や垂れが主題 → sculpt/cloth等へ形状変化を任せ、GNは繰返し/配置へ戻す。

### 用途別の検証提案

- **静止/遠景:** 外寸、部材厚、接地、棚の空き高を確認する。見えないjoinery/傷を生成しない。
- **近景/動画:** 接合、木目方向、ベベル、取手位置を確認する。扉/引出しの代表的な開閉量で干渉とpivotを調べる。製造寸法が要件なら可視化と別の受入条件を持つ。

## Products

筐体、機器、panel、回転体、ハードサーフェスで、primary surfaceと反復featureを分ける。近景の面品質が主題なら、bodyの編集しやすさを先に確保する。

**資料で確認:** Panelingの作者docsはmeshの面選択、plate、bolt instances、複雑度制限を分ける[BW10]。公式Manualの抽出にはBoolean solverの入力条件差[BW11]、Solidifyの厚み/座標条件[BW12]、Bevelの非破壊な面取り制御[BW13]がある。

### 正本と担当

- box系はbody mesh、回転体はprofile、長い押出形はpath/profileを正本にする。feature anchorsはbodyと分離して保持する。
- GNはvent、fastener、button、panel等の規則と寸法variationを担当する。主要bodyを全てGNで作る必要はない。

### 構築案

1. silhouetteを直接制御できるmesh/subdivision、Screw/回転profile、curve sweepから主要形状を選ぶ。
2. vent rows、bolt patterns、panel boundsを局所座標、明示point、control curveなどで定める。
3. 置くだけのbolt/端子はinstance、透過・影・silhouetteへ影響する穴はcutter/Booleanまたは明示meshにする。微細な溝はshader/decalとも比較する。
4. panel selection→inset/offset→厚み→金具配置を分ける。Boolean後にbodyを面取りするか、仕上げ済みmoduleを配置するかを形状から選ぶ。
5. 必要な加工範囲だけ実体化する。押し出しが閉solidを保証するとは扱わず、底面・壁・開口の接続を決める[BW03]。

**Semantic controls:** body/profile、feature masks、panel bounds、vent pitch/count、edge margin、connector refs、thickness、bevel width、detail tier。

### 失敗兆候と切替

- 小さなface、coplanar接触、ベベル破綻が増える → 寸法と入力形状を整理する。Boolean solver変更だけを万能repairにしない[BW11]。
- 厚みが面ごとに変わる → 使用する座標と非等方scaleを確認する[BW12]。scene全体へ無条件のApply Transformを指示しない。
- 単体heroの面品質や機械寸法拘束がGNより支配的 → bodyを手作りmeshまたは目的に合うCADへ切り替え、GNは反復detailに残す。

### 用途別の検証提案

- **静止/遠景:** silhouette、穴が必要な場所、主要厚みを確認し、表示上無益な幾何detailを省く。
- **近景/動画:** 斜光で面の連続性、ベベル幅、normalを確認する。assembly animationは各partのpivot/IDを保持し、毎frame変わるBoolean topologyが用途に合うか見る。

## Cables

ケーブル、配管、手すり、モール、pipe frameを「path・frame・profile・joint」に分ける。単純な1本は通常のCurve bevelで足りるか先に判断する。

**資料で確認:** Cableratorはguide pathとrope/coil/chain生成を分離する[BW14]。Sanctusの実装はsurface normalに沿うendpoint、offset、tips、太さ/束/ねじれを分ける[BW15]。公式抽出ではprofile sweep[BW16]、再標本化[BW17]、normal/tiltによる向き[BW18]を確認した。

### 正本と担当

- smooth cableはBézier、配管は直線＋bend、モールは輪郭、構造memberはedge graphを正本候補にする。
- GNはsampling、断面sweep、支持具/connector配置、strandの束を担当する。jointの特別なmeshは外で作ってよい。

### 構築案

1. pathの制御点はart directionに使う。曲線の評価密度、支持具のピッチ、断面の分割数を独立にする。
2. 円・角管・U字・装飾profileを別に作り、必要なsamplingの後でsweepする。pipe内部が見えるなら内外surface、厚み、capを明示する。
3. tangentに加えてrollを決めるnormal/tiltを選ぶ。固定up、minimum twistなどの適性を見て、vertical segmentと閉curveのseamを扱う[BW18]。
4. endpointへconnector、弧長に沿ってclamp、曲がり/分岐の意味からelbow/teeを置く。複数sweepを交差させるだけで連続jointが完成するとは考えない。
5. rope/coilはmaster pathのframe内にstrand offset/helixを作り、その線へprofileを与える。形状変更と細部密度を分ける。

**Semantic controls:** path、profile/diameter、bend radius、roll/twist、strand count/pitch、sag、endpoint refs、surface clearance、support spacing、detail tier。

### 失敗兆候と切替

- 断面が反転する、角で潰れる、閉路にseamが出る → frameと曲率/断面サイズを調べる。単にsample数を増やして隠さない。
- 支持具の間隔が端で変わる → Resample Lengthを厳密pitchとみなさず、使用長/端部の残余長方針を持つ[BW17]。
- 衝突・慣性・揺れが主題 → rig/simulationへpathの時間変化を任せ、GNは厚みとdetailを担当する。

### 用途別の検証提案

- **静止/遠景:** path silhouette、接続点、急なbendを確認する。profile分割とbraid detailは画面上の必要量へ落とす。
- **近景/動画:** joint、cap、surface clearance、curve directionを確認する。長さ変化時は安定countと固定pitchの優先を決め、topology/IDの変化を代表frameで見る。

## Layouts

床、壁kit、フェンス、室内配置を扱う。配置済み部品を組み立てる処理と、接続・通路・隣接条件を解く処理を分ける。

**資料で確認:** WFC maintainerはtileの隣接制約伝播と、矛盾により解を返せない場合を説明する[BW19]。Infinigen Indoorsはasset generatorとlayoutのconstraint specification/solverを分ける[BW09]。これらをGNの標準機能とは扱わない。

### 正本と担当

- plan、grid cells、curve stations、explicit pointsと、そのtype/rotation/接続条件を正本にする。
- GNは確定したlayoutからmodule選択、transform、corner/end処理を実行する。表面模様だけならshaderも候補にする。

### 構築案

1. moduleの寸法grid、原点、軸、door/edge ports、許可rotation、corner/end/transitionを揃える。
2. checker、staggered brick、行ごとのvariantは座標やcell labelsの簡単な規則で作る。局所規則だけで済む場合はsolverを追加しない。
3. 部屋接続、通路、家具の機能的な間隔が主要課題ならlayout側で解き、GNへcell type/transformを渡す。
4. boundary cellを別branchにし、cut panelやend postを生成する。clip/Booleanが必要な端部だけ実体化する。
5. entrance、hero module、主家具配置にmanual overrideを残す。

**Semantic controls:** plan/grid、tile set、type labels、allowed rotations、port compatibility、edge/corner policy、exclusion masks、manual overrides、variation seed。

### 失敗兆候と切替

- 隣接の継目は合うのに行き止まり/通路閉塞が生じる → 局所接続と全体到達性を分け、layout側で確認する。
- 制約探索やbacktrackingがグラフの大半になる → 専用solver/スクリプトまたは手動layoutへ切り替える。GNをassemblyへ絞る。

### 用途別の検証提案

- **静止/遠景:** 境界、corner、module seam、入口の向き、主要通路を確認する。
- **近景/動画:** material scaleと共有cornerを確認する。seed変更による全置換を連続animationの代用にしない。部品の時間的な対応を設計する。

## Sources

全資料の確認日: **2026-12-03**。Pは一次資料の関連本文をopen/findで取得、Eは公式Manualの検索結果に抽出された具体本文のみ。Manualのopenは今回 `Internal Error / not accessible` となったため、Eを全文確認済みとしない。版表示は取得資料のもの、ユーザー環境の証明ではない。動画・blend内部・runtime性能は未確認。設計案は原典の保証ではない。

| ID | 出典URL | 版/日付・取得範囲 | 支える具体claim |
|---|---|---|---|
| BW01 | [Müller et al. — Procedural Modeling of Buildings](https://peterwonka.net/Publications/pdfs/2006.SG.Mueller.ProceduralModelingOfBuildings.final.pdf#page=1) | SIGGRAPH/TOG 2006・P、著者公開論文の方式説明 | mass/facade/detail、scope、fixed/relative split、occlusion/snap |
| BW02 | [Pavel Oliva — Buildify](https://paveloliva.gumroad.com/l/buildify) | asset 1.0、Blender 3.2記載・P、作者説明のみ | control facesとmodule collectionsによる建築assembly。現行互換性は未検証 |
| BW03 | [Extrude Mesh](https://docs.blender.org/manual/en/5.2/modeling/geometry_nodes/mesh/operations/extrude_mesh.html) | 5.2 LTS・E | selected extrusion、top/side、元の背面を残さない。regionとindividualの相違 |
| BW04 | [Collection Info](https://docs.blender.org/manual/en/5.2/modeling/geometry_nodes/input/scene/collection_info.html) | 5.2 LTS・E | child instances、名前順、transform/reset、改名時の再評価注意 |
| BW05 | [Parish & Müller — Procedural Modeling of Cities](https://people.eecs.berkeley.edu/~sequin/CS285/PAPERS/Parish_Muller01.pdf) | SIGGRAPH 2001・P、原著論文 | maps→roads→lots→buildings、global goals/local constraints |
| BW06 | [Chen et al. — Interactive Procedural Street Modeling](https://www2.cs.uh.edu/~chengu/Publications/streetModeling/street_modeling.html) | SIGGRAPH/TOG 2008・P、著者研究ページ | direction fieldとroad graph編集を併用。リンク先動画/実装は未確認 |
| BW07 | [geonodes — Furniture](https://al1brn.github.io/geonodes/demos/furniture/) | 固定版/日なし・P、maintainer docs | resources/modelsとassembly、outer/inner bounds、板厚から内部空間を導出。独自API |
| BW08 | [Lucas Knepper — Old Bookshelf](https://superhivemarket.com/products/old-bookshelf-procedural/docs) | 本文5.0+、metadata 4.2–5.1・P、作者docs | edge handles、板厚/棚数/余白、book collection。版表記の整合は未確認 |
| BW09 | [Raistrick et al. — Infinigen Indoors](https://openaccess.thecvf.com/content/CVPR2024/papers/Raistrick_Infinigen_Indoors_Photorealistic_Indoor_Scenes_using_Procedural_Generation_CVPR_2024_paper.pdf#page=1) | CVPR June 2024・P、原著論文の方式説明 | GN/modifier/mesh/simulationの併用、asset生成とlayout制約/solverの分離 |
| BW10 | [Sanctus — Paneling](https://sanctusnodes.com/documentation/main/en/topic/paneling/) | 固定版/日なし・P、作者docs | mesh/面選択、plate、bolt instances、face limit。内部algorithmは未確認 |
| BW11 | [Mesh Boolean](https://docs.blender.org/manual/en/5.2/modeling/geometry_nodes/mesh/operations/mesh_boolean.html) | 5.2 LTS・E | solverの入力条件/性能差。非多様体・自己交差対応の計算cost |
| BW12 | [Solidify](https://docs.blender.org/manual/de/5.2/modeling/modifiers/generate/solidify.html) | 5.2 LTS・E、英語本文/一部訳語 | surfaceへの厚み、normal条件、局所座標と非等方scaleによる厚み変化 |
| BW13 | [Bevel](https://docs.blender.org/manual/id/5.2/modeling/modifiers/generate/bevel.html) | 5.2 LTS・E、英語本文/一部訳語 | 非破壊の面取り、幅/segment/selection、overlap clamp |
| BW14 | [Cablerator — Curve Presets](https://cablerator.readthedocs.io/en/latest/presets/index.html) | banner 1.0、本文update 1.5.0・P | guide curveとrope/coil/chain、spacing/length remap。動画は未視聴 |
| BW15 | [Sanctus — Cable On Surface](https://sanctusnodes.com/documentation/main/en/topic/cable-on-surface/) | 固定版/日なし・P、作者docs | endpoint normal、surface offset、tips、本数/ねじれ/半径の分離 |
| BW16 | [Curve to Mesh](https://docs.blender.org/manual/en/5.0/modeling/geometry_nodes/curve/operations/curve_to_mesh.html) | 5.0・E | profile sweep、profileなしはedge列、capの条件 |
| BW17 | [Resample Curve](https://docs.blender.org/manual/en/5.2/modeling/geometry_nodes/curve/operations/resample_curve.html) | 5.2 LTS・E | poly spline化、count/length/evaluated、Lengthは近似spacing |
| BW18 | [Set Curve Normal](https://docs.blender.org/manual/ja/5.2/modeling/geometry_nodes/curve/write/set_curve_normal.html) | 5.2 LTS・E | normal方式とtilt、minimum twist/Z-up、custom normalの回転注意 |
| BW19 | [mxgmn — WaveFunctionCollapse](https://github.com/mxgmn/WaveFunctionCollapse) | master、SHA未固定・P、maintainer README | tile adjacency propagation、制約、矛盾。Blender native実装ではない |

実制作で使えた場合は、対象版、入力範囲、観察された破綻、選んだ代替法を [knowledge.md](knowledge.md) のmethod/assetへ戻す。本書の未実行提案を、資料を読んだだけでtestedへ昇格しない。

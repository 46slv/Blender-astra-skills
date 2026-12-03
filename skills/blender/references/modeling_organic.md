# 人物・生物・髪・布のモデリング判断

対象: characters、organic forms、hair / fur、cloth / fabric。
状態: **SYNTHESIS（資料に基づく設計案） / Blender未実行**。確認日: 2026-12-03 JST。
recipeは表現選択と構築候補。出典で確認できた機能を `[Sx]` で示し、独自の組合せや判断と区別する。

目次: 1. ルーティング / 2. 形状の正本 / 3. 人物・生物 / 4. 髪・毛皮 / 5. 布・衣服 / 6. 具体例 / 7. 出典

consumerからの入口は [modeling_router.md](modeling_router.md)。
field、mask、ID、instancesの共通設計は [geometry_nodes_patterns.md](geometry_nodes_patterns.md)。
animeの束髪・前髪・shared-root shell・ribbon clumpを選ぶときは [anime_hair.md](anime_hair.md) を読む。

## 1. ルーティング判断

| 主な要件 | 表現の第一候補 | GNで有効な担当 |
|---|---|---|
| 特徴的な顔・解剖・生物の輪郭 | authored base mesh / sculpt | 局所変位、proportion補助、付属物、反復処理 |
| 関節・表情を動かす | deformation用topology + rig / corrective shapes | 拘束を保つ補助処理、表面detail、変位blend |
| 角・触角・尾の中心線と太さを変える | curve + profile / taper、必要なら手作業mesh | path変形、断面制御、反復配置 |
| 流れと分け目のある髪 | authored guides + surface attachment | 補間、root密度、長さ/太さvariation、surface追従 |
| 固有の形を持つ束髪 | shell / ribbon / authored clump | sourceの配置、guide変形、scale、attachment |
| 短い毛皮 | surface上のcurvesと領域mask | root生成/補間、密度、長さ、viewport量 |
| 衣服の寸法・型・固定pose | panel / shell / sculpted shape | 寸法関係、pleats、stitches、pattern反復 |
| 接触するdrape・動く布 | panel / rest shape + cloth solver | solver前後の形状、mask、装飾、結果の派生 |

静止時のsurface生成、変形に適したtopology、rig、物理挙動は別の問題として扱う。
「GNで生成できた」を、そのままanimation-readyやsimulation-readyの根拠にしない。
一方、GNをretopologyから排除しない。重要loopを人が指定し、残りをrelaxする補助の制作例がある。[S2]

## 2. 形状の正本とGN担当

| 対象 | 保持する正本 | 導出してよい部分 |
|---|---|---|
| Character | 形状source、変形topology、rig、必要なcorrective | 鱗・棘・毛・装備、補助mesh、局所detail |
| Hair / fur | guidesまたはclump、表面/UV attachment、意味mask | interpolated curves、root分布、密度variant |
| Cloth | panel/seam、rest shape、拘束、採用したdeformation方針 | stitches、weave、blend、consumer向け出力 |

topologyを変えるcontrolと、同じ頂点対応のまま形を変えるcontrolを区別する。
UV、weights、shape keys、sculpt layers等が依存する部分は、変更時にどこまで影響するかを考える。
既存sourceが強い場合、そのsourceを失う全面generator化を既定にしない。

## 3. Character recipe — 形状判断と変形構造を分ける

### 構築の考え方

1. silhouette、比例、顔や関節のlandmarkをbase mesh / sculptで決める。
2. 静止assetか、どの範囲まで動くassetかを判定する。
3. 動く場合はarticulationと部品接触に対応したtopologyを作る。
4. rig / shape / correctiveの方針を決め、必要な変形へ合わせる。
5. 鱗、棘、毛、服飾、微細変位を、その構造に従う形で足す。

Studioの人物制作では、後工程へ進む前にretopologyを承認し、縫い目/接触部へloopを置き、joint pivotをrig側へ渡している。[S1]
この制作判断から、見た目のdetailとdeformationを支える構造を同じ段階で一括生成しない方針を取る。
背景人物などでは既存base meshが使える場合もあり、毎回の新規retopoを必須にしない。[S1]

### 意味controls

- 用途で必要な体格/比率、appendage length / curve、付属物の位置。
- 鱗・棘・毛が生える領域、向き、大きさ、密度。
- topologyや頂点対応を変える生成parameterは、shape-only controlsと分けて示す。
- 解剖学的に別物になる無制約なslider群より、今回必要なvariationを少数にする。

### GNによるretopo補助

重要loop / vertexはartistが設計し、そこをpinして周囲をrelaxする分担ができる。[S2]
sourceの方法はoffline subdivision / organic deformation向けprototypeであり、全用途の自動retopoではない。
同じ考えを使う場合も、どこを動かしてよいかを先に決め、生成meshへ後から「良いedge flow」を期待しない。

### 失敗兆候 → 表現切替

| 兆候 | 戻る判断 |
|---|---|
| 静止姿勢は合うが関節や顔が潰れる | topology / weights / correctiveを切り分けて確認 |
| voxel化したmeshをそのまま最終変形用にしたい | uniform remeshとdeformation topologyを区別する[S3] |
| shape keysやsculpt layersの後で頂点対応を変更する | 下流依存を確認し、sourceからの再構築範囲を決める |
| 表面装飾だけを増やしても似ない | 顔・比例・大きな面へ戻る |
| 一つのcurve generatorで固有の角/触角形状が出せない | authored profile、複合source、直接meshへ移る |

### その用途の検証案

静止assetなら主要viewの輪郭・比例と接触部を見る。animation用途なら要求された表情/関節域を実際に変形させる。
appendageや装飾は、根元の追従とbodyとの干渉を局所確認する。
「quadが多い」「scriptが成功した」だけを変形品質の代用にしない。

## 4. Hair / fur recipe — guidesと密度を分離する

### 構築の考え方

1. 生え際、分け目、主要な流れ、束silhouetteを決める。
2. strand系なら少数guides、束系ならshell / ribbon / clumpをsourceにする。
3. surface、UV、rest状態、transformの対応を決める。
4. guidesを補間するか、surfaceからcurvesを生成するかを選ぶ。
5. 長さ、太さ、clump、roughness等を、形を保てる順序で調整する。
6. 必要なsurface deformationへ追従させ、viewport量と最終量を分ける。

Interpolate Hair Curvesはguide補間を行い、surfaceとUVが必要。island分離、density mask、viewport量等のcontrolsを持つ。[S4]
Deform Curves on SurfaceはUVで定めたrootと元/変形後surfaceからcurveの移動・回転を求める。[S5]
後段でdeformする構成では、補間時のrest状態をその期待に合わせる。[S4]
これらの機能はstrand同士の衝突や髪の物理simulationを保証するものではない。

### 意味controls

- 生える領域、生え際のtransition、root density、長さrange、root-to-tipの変化。
- guideの影響距離/本数、分け目、束の強さ、細い乱れ、viewport量。
- guideの形を変えるcontrolと、同じgroomの密度を変えるcontrolを独立させる。
- 束髪では独立clumpだけで全てを埋めず、root continuityが必要な領域を見分ける。[anime_hair.md](anime_hair.md)

### 失敗兆候 → 表現切替

- 近い別部位や左右のislandから混ざる → guideの影響範囲とpartingを確認する。
- rootが浮く・滑る・回転が崩れる → UV、surface、rest、transform、modifier順序を確認する。[S4][S5]
- 密度やrandomを変えると髪型が崩れる → main guides / clumpsを固定し、細部だけを変える。
- 短毛の設定で長髪を制御しようとする → guides、束、必要な動きの表現へ戻る。
- 固有のcurl / fork / haneがgeneric curveで弱くなる → 手作業source clumpを残す。

### その用途の検証案

低密度で流れとattachment、高密度で分け目・束・negative spaceを見る。
表面が動く用途では必要なposeを変え、rootとface framingの変化を確認する。
近景ならroot/先端、遠景ならouter silhouetteを優先し、全strandの細部検査を儀式化しない。

## 5. Cloth / fabric recipe — 型、drape、correctiveを先に選ぶ

### 構築の考え方

1. 固定pose、動くcloth、poseに合わせたcorrectiveのどれが必要か決める。
2. panel / shell、縫い線、寸法、余裕、固定箇所を作る。
3. 重力・接触が必要ならcloth solverへ渡し、固定形状ならsculpt / procedural pleats等を選ぶ。
4. poseによる見え方を制御するならrig / corrective / baked detailを組み合わせる。
5. stitches、編み目、表面繊維は基本形が決まってから、必要な距離だけ生成する。

pinはvertex groupのweightで拘束し、sewingは異なる部分の頂点を近付けるsprings。[S6]
Dynamic Meshのrest更新と固定rest shapeは挙動が異なる。[S6]
これらをGNの型/装飾generatorと分け、GNを使うためだけにcloth solverまで自作しない。

### 意味controls

- garment寸法、panel比率、形状の余裕、pleat幅/個数、厚み。
- pin領域、縫製関係、rest shape、動かす範囲。
- decorative stitch間隔、weave scale、detailが必要な領域。
- 形のcontrolsと物理parameterを別groupにし、一方の値で他方の設計ミスを隠さない。

### 変形と皺の分担

Studioの衣服制作はjacket/pantsのshape sculptと、他部分のrig / Surface Deformを組み合わせている。[S7]
そのshape-based workflowでは、腕を上げる皺と捻る皺を単純加算すると不自然になり、複合pose用shapeが必要になる制約を記している。[S8]
この例から、GNでblendできることと、複合変形が自然になることを分けて判断する。

### 失敗兆候 → 表現切替

- 皺がsurface上を泳ぐ → rest/UV/変形との対応を確認し、必要ならsculpt/bakeへ戻る。
- pinとsewingを同じ拘束として設計している → 固定したいのか、二辺を寄せたいのかを決め直す。
- solverが不適切なpanelや初期の深い貫通まで直す前提 → panel形状と接触条件を先に修正する。
- decorative geometryが重く基本形の判断が遅い → detailを減らし、必要な距離でのみ使う。
- 複合poseの皺が干渉する → corrective、mixing方法、simulationの採否を再検討する。

### その用途の検証案

型や固定poseはsilhouette、seam、余裕を確認する。動く用途では必要なpose/接触で貫通と伸びを見る。
correctiveは実際に混ざるposeで確認し、単独shapeの見栄えだけで承認しない。
布の見え方に寄与しない編み目や繊維を、検証のために全量生成しない。

## 6. 具体例 — 短い毛皮とマフラーのあるキャラクター

bodyの形状・変形topologyを正本にし、furはbody surfaceへattachする別groomとして保持する。
顔まわりのmaskとguideを先に整え、密度で顔の輪郭を隠さない。
マフラーは固定poseならauthored形状、揺れる必要があればpanel / rest形状とcloth方針を用意する。
furの表面追従をbodyの変形確認で、マフラーのdrapeを接触確認で判断する。
一つのGN graphへ全てを押し込まず、編集意図が異なるsourceを保つ。これは[S4]–[S6]からの設計案で、実行済みassetではない。

## 7. 出典と適用限界

全資料は2026-12-03に**一次資料の検索本文を確認**。全文取得は不能。動画視聴やnode assetの実行はしていない。
観測版はsourceの表示であり、対象hostや現行releaseを断定しない。exact socket / modifier挙動は必要時に対象版で確認する。

| ID | URL / 観測版 | 具体的に支える事実 |
|---|---|---|
| S1 | [Generic Retopology](https://studio.blender.org/training/realistic-human-research/retopology/) / Julien Kaspar、Realistic Character Workflow | retopo承認、seam/landmark loops、pivot共有、既存base meshの利用可能性 |
| S2 | [Retopology Modifiers — Pinning & Relaxing](https://studio.blender.org/blog/retopology-modifiers-pinning-relaxing/) / 2024-01-22 | 重要loop/vertexをpinしGNで周囲をrelax。offline subdiv / organic向けprototype |
| S3 | [Remeshing](https://docs.blender.org/manual/en/dev/modeling/meshes/retopology.html) / dev URL、表示5.4 | uniform remeshとdeformation向けretopoの用途の違い |
| S4 | [Interpolate Hair Curves](https://docs.blender.org/manual/th/4.5/modeling/geometry_nodes/hair/generation/interpolate_hair_curves.html) / 4.5 LTS、th localeの英語本文 | guide補間、surface/UV、rest、parting、density mask、viewport量 |
| S5 | [Deform Curves on Surface](https://docs.blender.org/manual/de/5.3/modeling/geometry_nodes/curve/operations/deform_curves_on_surface.html) / 5.3表示、de localeの英語本文 | UV root、original/evaluated surface、rest属性による移動/回転。UV変更の注意 |
| S6 | [Cloth Shape](https://docs.blender.org/manual/en/5.0/physics/cloth/settings/shape.html) / 5.0 | pin weights、sewing springs、Dynamic Meshとrest shape |
| S7 | [Clothing Shapes](https://studio.blender.org/training/realistic-human-research/clothing-shapes/) / Julien Kaspar、制作例 | shape sculptとrig / Surface Deformの分担 |
| S8 | [Vector Displacement & Blending](https://studio.blender.org/training/realistic-human-research/baking/) / 同制作例 | maskによるshape map混合、複合poseに対する単純加算の限界 |

制作例のrest pose、採用したrender制約、prototypeの既定値を全projectの規則へ一般化しない。
ここで提案したrecipeの形状適合・deformation・性能・transferは、実作業で観測するまでは未検証として扱う。

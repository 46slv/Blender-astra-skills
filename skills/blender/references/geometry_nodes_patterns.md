# Geometry Nodes — モデルを設計する共通パターン

対象: 分野を横断するGNの考え方、制御設計、配置、field/attributeの問題。
確認日: 2026-12-03 JST。公式資料で確認した機能に出典番号を付け、構成・判断は**設計提案**として記す。
本追加ではBlenderを実行しておらず、掲載する構成は完成graphや動作検証済みrecipeではない。
exact node/socket/APIは対象versionで確認する。[authoring.md](authoring.md) が実装時の詳細を持つ。

目次: 1. 入力と正本 / 2. Field / 3. 配置・sweep・scatter / 4. Identity /
5. Realize / 6. 座標とhit / 7. 反復と時間 / 8. 不具合の判断 / Sources。

## 1. GNの入力は「形を決めるもの」にする

まず正本を決める。建物のcontrol mesh、配管のcenterline、葉source、植生mask、家具の部材寸法等。
GNが受け取るmodifier入力は、元objectまたは前段modifierの結果であり、後段modifierへ出力を渡せる。[G09]
この性質を使い、手作業sourceと手続き的な関係を組み合わせる。

設計では次の違いを保つ。

| 項目 | 例 | 判断 |
|---|---|---|
| Source | 輪郭curve、葉mesh、窓collection、地面 | sourceを差し替えても何を保つか |
| 意味のある領域 | 開口、枝先、歩道、地面、固定点 | geometryのどの要素に意味を持たせるか |
| Controls | 幅、板厚、間隔、樹高、密度、曲率、seed | ユーザーの変更意図と対応するか |
| 導出する関係 | 中心位置、内寸、接地、端部、向き | independentに編集すると矛盾する値を計算で結ぶ |
| 出力 | instances、mesh、curves、consumer用派生 | 編集性・変形・exportの要求に合うか |

意味の違う値を一つのscaleやnoiseへ押し込まない。
棚なら外寸・板厚・内側のclearance、植生なら個体サイズ・個体密度・葉密度を分ける。
有効範囲と無効入力の扱いはgeneratorの用途に合わせる。自動clampで形の誤りを隠さない。

## 2. Fieldは、使われる場所で評価される

公式のfieldは、受け手のgeometry componentとattribute domainの文脈で評価される。
同じPosition/Index等のfieldを再利用しても、途中でgeometryが変われば結果は同じとは限らない。[G01]

**設計上の帰結:** 「このfieldは何のpoint/face/curve/instanceについての値か」を特定する。
建物のface法線で窓を向けたいのに、後段の部品meshのvertex法線を読めば意味が変わる。
nodeの接続が成立することと、意図した領域を評価していることは別である。

変更前の値が必要なら、その段階でCapture Attribute等によりgeometry上へ保持する。
Captureの匿名属性はそのgeometry出力とともに流す。別のgeometryへ値だけをつないで存在を期待しない。[G01][G08]
ただし任意のtopology変更・component変換で元要素との対応が保たれる保証にはならない。

named attributeを共有する場合は、意味・型・domain・座標系・誰が書くかを明らかにする。
標準属性やUV/vertex groupと不用意に名前を衝突させない。属性の有無とdomain変換を確認する。[G02]
あらゆるfieldを保存するのではなく、後で同じ値を必要とするものだけを保持する。

## 3. 三つのよく使う構成

### A. Source + slots + instances

窓、街灯、棚板、ボルト、岩、植物の配置に使う。
まず配置可能なslot/pointを作り、位置・姿勢・scale・variantを決めてsourceを参照する。
Instance on Pointsはsource geometryの参照をpointへ置き、point属性をinstanceへ渡せる。[G03]

設計では、**どこへ置くか**と**置く部品の形**を別にする。
kitにはorigin、向き、nominal寸法、接続anchorを定める。
全体寸法を変えるとき、部品を伸ばすか、個数を変えるか、隙間で吸収するかを選ぶ。
「並んだ」だけで、端部・角・入口・残り寸法が解決したと扱わない。

### B. Centerline + profile + local frame

ケーブル、枝、髪束、手すり等で、走行線、断面、太さ、taper、twist、端部を分ける。
これは表現設計であり、特定versionのsocket列を指示するものではない。
中心線と断面のsweepについては [built world](modeling_built_world.md)、
枝/草は [nature](modeling_nature.md)、束髪は [organic](modeling_organic.md) を読む。

曲率が大きい箇所の断面干渉、急なframeの反転、分岐接合を別に評価する。
鎖や階段のような固定長の部品は連続sweepと分け、pitch、向き、端の余りを設計する。
曲線を均等sampleしただけで、一定pitch・曲率限界・障害物回避が同時成立したとは考えない。

### C. Surface + masks + scatter

地面やbody surfaceから配置可能な領域を決め、候補点、asset選択、姿勢、個体差へ進む。
設計式の例は `density = base × region × slope × exclusion`。
これは意味付けの例であり、noiseから道路・湿地・日照が自動判定されるという機能ではない。
必要な値域と座標系を揃え、manual mask/例外指定を残す。

散布数の増加でsourceの品質や形の不足を埋めない。
点間隔は拡大されたasset同士の非干渉保証ではない。footprintや可視範囲に応じた配置判断を加える。
normalだけでは接線方向の回転が決まらないので、向きの基準やheadingも設計する。
木の幹、草、小石を全て地面normalへ同じように傾ける必要はない。根拠と詳細は [nature](modeling_nature.md)。

## 4. Identityとrandomnessを分ける

GNの`id`は必ず存在する属性ではなく、`Index`と同義でもない。[G02]
Instance on Pointsは入力pointのidを引き継げる。[G03]

再現性が必要なら、設計上は `element identity + seed + variation channel` を使う。
窓の種類、色、回転を同じ一つのrandom値へ連動させる必要はない。
collectionの並び順・生成順を変更したときに、何が変わってよいかを明らかにする。
Indexは現在の順番なので、削除・並替え後も同じ個体を指すとは限らない。

固定seedは、任意のtopology変更や点の全再生成を通じた不変性の証明ではない。
入力の位置/形だけを変える場合と、個数・接続・sourceの集合を変える場合を区別する。
例外を保持したい個体には別の明示ID/anchorを設ける設計も検討する。

## 5. Realizeは、必要な境界で行う

Realize Instancesは参照を実geometryへ展開し、個別形状への操作を可能にする一方、
複雑なsourceを大量に展開すると性能への負担が増え得る。[G04]
したがって、配置/変換で足りる段階はinstancesを保ち、具体的な後段処理が必要なときに展開する。

「agentがmeshを数えやすい」ことだけを理由に全realizeしない。
評価後のinstancesを含めた観測は [authoring.md](authoring.md) と既存の観測helperを使う。
geometryへの展開、modifier適用、bake、exportは同じ操作ではない。
consumerが必要とする派生出力を別に作り、編集用sourceを残す。

入力の範囲から、instance数とsource規模、展開後の増加を見積もる。
例えば葉が木一体あたりN枚、木がM本なら、少なくともその配置規模N×Mを意識する。
これは負荷の見通しであり、時間・メモリの実測値ではない。固定node数やpolygon数の閾値を万能基準にしない。

## 6. 位置を取るときは、座標系と失敗時の扱いを決める

Raycastはtarget meshへの交点、normal、distanceとIs Hitを返す。
miss時のHit Distanceはray lengthであり、「接地した距離」ではない。[G05]

設計時にはsource位置、target、方向、normal/upを同じspaceへ揃える。
hitした場合のoffset、hitしなかった場合に除外・位置保持・別候補へ切替のどれを行うかを決める。
反対側の壁、庇、上階等にhitする可能性を、検索方向や対象領域で区別する。

中心点のhitだけでは幅のある家具の全脚が接地したことにならない。
normalへの整列だけでは端点・巻き方向・ねじれが決まらない。
AABBは衝突候補の絞込みに使え、表面接触の最終証明にはならない。
詳細なassembly frame/contactは [authoring.md](authoring.md) が扱う。

## 7. 配置、反復計算、時間発展を選び分ける

| 関係 | 設計の候補 | 例 |
|---|---|---|
| 各要素を独立に計算できる | point生成・field・instance配置 | 窓slot、等間隔棚板、規則的なbolts |
| 前回の結果を次の計算へ渡す | Repeat Zone、必要なら通常Pythonでsource生成 | 逐次成長、一定回数のrelax、段階的な構造 |
| 前の時刻の状態が次へ影響する | Simulation Zoneまたは適切なnative solver | 落下、蓄積、履歴を持つ運動 |

Repeat Zoneは指定回数の反復でstateを引き継ぐ。[G06]
Simulationはframe間のstateを扱い、cache/bakeにより非順次frameの出力にも対応する。[G07]
表はこれらの機能から導く選択指針。便利なzoneを全ての生成処理へ入れる必要はない。
単に時間を入力した変形で足りる動きと、履歴・衝突を必要とする動きは分ける。

## 8. 不具合を形の意味に戻して考える

| 症状 | 最初に疑う境界 |
|---|---|
| 形は出るが選択領域や密度が違う | fieldのconsumer/domain、maskのspace・値域、途中のtopology変更 |
| 寸法変更で金具まで伸びる | source寸法と配置寸法、部材のscale policy |
| 変えるたび別の個体の色/種類が動く | Indexを恒久ID扱い、source順変更、seed/channelの依存 |
| 足が浮く、左右が反転、二重に移動する | origin/anchor、objectとworldの混在、parent transform、hit/no-hit |
| curveの端・曲がり・分岐だけ壊れる | sampling、profile/frame、cap、局所曲率、接合の別設計 |
| 評価が重くなる | 無用なrealize、source×配置数、過剰なdetail、必要範囲外の生成 |

研究/未実行コードでは、この表から確認案を示す。
実制作では、原因を区別できる少数の値・診断geometry・必要なviewを観測する。
graphのnode数やスクリプトの正常終了だけをモデル品質の証拠にしない。

## Sources — 機能の根拠

確認日: 2026-12-03 JST。以下は**一次資料の検索本文を確認**したもの。
ページ全文の直接取得は不可だった。取得箇所を超える機能・現行版・実機対応は主張しない。
可変URLの表示版は取得時のもの。版をまたぐ具体的なsocket構成はここでは示さない。

| ID | 一次資料・観測版 | 支える主張 |
|---|---|---|
| G01 | [Fields](https://docs.blender.org/manual/ja/5.2/modeling/geometry_nodes/fields.html), 5.2 | consumerのcomponent/domainで評価、同じfieldでも入力geometry変更で結果が変わる、変更前の値のcapture |
| G02 | [Attributes Reference](https://docs.blender.org/manual/en/5.1/modeling/geometry_nodes/attributes_reference.html), 5.1 | attributeの型/domain、positionのspace、optionalなid、UV等の属性 |
| G03 | [Instance on Points](https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/instances/instance_on_points.html), 取得時5.3表示 | geometry参照の配置、point属性とidの引継ぎ |
| G04 | [Realize Instances](https://docs.blender.org/manual/en/5.0/modeling/geometry_nodes/instances/realize_instances.html), 5.0 | 実geometryへの展開、後段の個別操作、大量の複雑なinstance展開の負担 |
| G05 | [Raycast](https://docs.blender.org/manual/en/4.5/modeling/geometry_nodes/geometry/sample/raycast.html), 4.5 | hit/normal/distance、Is Hit、miss時distanceはray length |
| G06 | [Repeat Zone](https://docs.blender.org/manual/en/4.4/modeling/geometry_nodes/utilities/repeat_zone.html), 4.4 | 指定回数と反復間のstate引継ぎ |
| G07 | [Simulation Nodes](https://docs.blender.org/manual/ja/4.5/physics/simulation_nodes.html), 4.5 | 前frameからのstate、cache、非順次render用bake |
| G08 | [Capture Attribute](https://docs.blender.org/manual/ja/4.5/modeling/geometry_nodes/attribute/capture_attribute.html), 4.5 | 評価値を匿名属性としてgeometryへ保持し、そのgeometry出力を後続へ渡す |
| G09 | [Geometry Nodes Introduction](https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/introduction.html), 取得時5.3表示 | modifierの前後でgeometryを受け渡す構成 |

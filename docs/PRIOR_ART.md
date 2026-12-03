# Prior art — seed map for research

This file is a starting point, not a shortlist Astra is expected to choose from.

The project should research broadly enough that its final architecture is not merely a remix of the first Blender Agent repositories we happened to find.

## Research posture

For each important design problem, Astra should generate several plausible solution families and use Luna/subagents to investigate them independently when useful.

Ask research workers for compact answers with current sources/code, what the approach is actually good at, its limitations, and what mechanism may transfer.

Astra owns synthesis. Research findings are inputs, not architecture authority.

Search outside Blender when the problem is more general than Blender.

Relevant adjacent fields may include:

- computer vision and active perception;
- robotics / visual servoing;
- CAD / geometric constraints;
- procedural modeling and scene grammars;
- Houdini-style workflows;
- game-editor prefabs / scene assembly;
- HCI and direct manipulation;
- differentiable rendering / inverse graphics;
- 3D vision and correspondence;
- production asset pipelines;
- autonomous software agents and Computer Use.

## Current Blender-agent seeds

### `ifBars/blender-agent-studio`

https://github.com/ifBars/blender-agent-studio

High-value ideas observed so far:

- Astra-oriented execution guidance;
- staged modeling workflows;
- reference cameras and overlays;
- landmarks;
- multiview inspection;
- bounded Blender tooling;
- reusable modeling/validation/GN/character workflows.

Inspect the current code before reusing anything. Borrow mechanisms, not necessarily its overall topology.

### `RobLe3/cc-blender-skill`

https://github.com/RobLe3/cc-blender-skill

Especially interesting for reference-driven work:

- source-part segmentation;
- contour analysis;
- orthographic registration;
- masks/components/landmarks;
- overlays;
- multiview fitting;
- render → compare → adjust loops;
- image-analysis helpers.

This is an obvious place to look before rebuilding deterministic visual-analysis utilities.

### `CheshireJCat/create-3d-model-skill`

https://github.com/CheshireJCat/create-3d-model-skill

A Codex-shaped derivative of the broader reference-to-3D Skill stack. Useful if its packaging or helper set can be reused directly.

### `nodecue/blender-node-skills`

https://github.com/nodecue/blender-node-skills

A strong seed for Geometry Nodes knowledge, node/socket/version handling, and graph-oriented agent workflows.

#### 2026-12-03 再確認 — 保守終了と採用範囲

[元 README](https://github.com/nodecue/blender-node-skills) は保守終了を明記する。
GitHub の archive 表示は 2026-10-01、README の表記は 2026-10-02。
上の評価と本 repo に残る probe の実機知見は過去の採用理由として保持するが、
今後の API 対応や workflow 全体の有効性を保証する資料にはしない。

作者は 2026-10-01、Codex `gpt-5.6-sol` / Blender 5.2.2 / official Blender Lab MCP の
50-check task を **各条件 1 run** で比較し、Skill なしと full Skill がともに 50/50、
full Skill は処理時間と入力 token を増やしたと報告している。
単一課題の作者報告なので、Skill 全般の効果や別モデル・別課題へ一般化しない。

採用価値が残るのは、実行中 Blender を node/socket identity の正本にすること、
必要時だけ参照すること、host 接続と Skill の知識を分けること。
全 probe/verify 手順を常時実行するより、現在の不明点を解く部分だけ使う。
[Skill 原文](https://github.com/nodecue/blender-node-skills/blob/main/skills/geometry-nodes/SKILL.md)
と [code-mode 参照](../skills/blender/references/codemode.md) にその境界を残す。

### `Aztech-Lab/EZ_Blender`

https://github.com/Aztech-Lab/EZ_Blender

Interesting because it explores a very different multi-agent Plan-and-ReAct topology. Even if this repository ultimately prefers Astra-solo operation, contrary architectures are useful research evidence.

### `achimala/dream-loop`

https://github.com/achimala/dream-loop

Interesting for visual closed-loop iteration and critic-driven refinement.

### `Top3d-ai/world-builder`

https://github.com/Top3d-ai/world-builder

Interesting for autonomous environment/world construction and repeated scene refinement.

## Adjacent prior art — Code mode（2026-12-03）

[Cloudflare: Code Mode — give agents an entire API in 1,000 tokens](https://blog.cloudflare.com/code-mode-mcp/)
（Matt Carey、2026-02-20）は、必要な API schema を検索し、複数 call をコードで合成し、
次の判断に必要な結果だけ返す設計を説明する。

この repo では、既存 bpy channel 上で API 選択と Python authoring を改善する参考にする。
Python で GN graph を作り、編集可能な control を残す構成にも適用できる。
新しい server、汎用 executor、大量の薄い tool を追加する理由にはしない。
Cloudflare 固有の sandbox・権限・token 削減率は Blender の保証に転用しない。
研究・未実行コード作成と scene 実行の routing は
[codemode.md](../skills/blender/references/codemode.md)、実行結果と timeout の扱いは既存
[runtime.md](../skills/blender/references/runtime.md) に分ける。今回、新たなコード流用はない。

## Questions worth researching

This is intentionally open-ended. Examples:

- How much better is Astra at direct GUI manipulation than scripted Blender control for different task classes?
- Can Astra discover and maintain spatial state reliably enough to avoid a large adapter layer?
- Which visual augmentations materially improve fine-detail recognition, and which merely add noise?
- Can semantic segmentation or correspondence be generated on demand more effectively than fixed CV pipelines?
- Can reference/model camera fitting be solved automatically enough to make visual comparison dramatically better?
- What procedural abstractions make Geometry Nodes easiest for an AI to author and repair?
- Can parts, anchors, contacts and support relations become a general scene-assembly language?
- Are there useful ideas in CAD constraint solvers or robotics contact reasoning that outperform ad-hoc GN logic?
- How should an AI choose its next view or zoom level to reduce uncertainty fastest?
- Which parts of existing Skills are actually useful in real Blender sessions rather than attractive on paper?
- What would a Blender workflow look like if designed specifically for a frontier multimodal model rather than for a human artist?

The best research questions may emerge only after implementation begins.

## Reuse policy

Before copying third-party code, inspect current source, provenance and license.

Prefer reuse when it saves work or preserves a stronger mechanism. Prefer a fresh implementation when integration cost, assumptions, quality or licensing make reuse worse.

Do not preserve local architecture merely to differentiate this repository from upstream. If an existing solution is already better, use it.

# 12 · Performance and motion

Local Windows Chromium 159.0.8154.6, signed disposable fixture, one worker, 320×640 reduced motion. Three sequential navigations per route in one browser context. Values are Navigation Timing loadEventEnd in milliseconds and rounded sum of observed layout shifts without recent input by network idle. These are early samples, not field CLS or capacity tests.

| Route | Load ms in order | Early shift sum each run |
|---|---|---|
| Dashboard | 161, 97, 211 | 0.0062 |
| Visuals | 114, 116, 95 | 0.0316 |
| Exams | 116, 95, 92 | 0 |
| Classroom | 121, 96, 112 | 0 |

First capture run recorded 140635 transfer bytes for JS resource names ending in .js on root and 152458 on visuals. Sequential cache, prefetch and resize affect interpretation. Do not subtract these to estimate route cost. System fonts avoid a new font request. Existing inline role SVGs avoid model loads. Long whiteboard stacks, client rerenders and future reader memory require profiling.

Proposed pre-5B budgets for comparable cold fixtures: initial compressed JS growth ≤15 KiB per route, no renderer on first load, no remote font, one visible portrait ≤60 KiB with reserved dimensions, initial shift sum ≤0.1, p75 interaction to paint ≤200ms. Validate with isolated cache, at least 20 comparable trials per route and a low-resource phone. Record median, p75, outliers, long tasks, heap after ten document switches and touch/keyboard response. Fail on retained private pages or monotonic leaked resources. Page one bounded text preview at a time. No measured interaction latency or heap baseline yet.

## Rendering decisions

Start with text and rights-cleared static portraits. Switch expression only on confirmed state change. Optional layered 2D requires stable anchors, bounded decoded textures and fallback when any layer fails. Prefer 120–160ms opacity or transform, no layout motion or motion delay on input. Profile dropped frames and stop offscreen work. Motion libraries require demonstrated orchestration benefit and bundle review. Live2D needs runtime and model clearance. VRM with Three.js requires separate loader, avatar, GPU, context-loss and mobile thermal checks. Defer both.

Use speech start, pause, end and cancellation for speaking state. Admit lip cues only with actual timing support. No synthetic phoneme precision from elapsed time. Reduced motion uses still swaps without loops. Text-only unloads optional artwork and keeps names, transcript and controls. See [motion research](../PHASE_5_ANIMATION_TECHNOLOGY_RESEARCH_PLAN.md).

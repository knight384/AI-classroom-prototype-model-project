# 06 Rendering Technology Selection

Follow the [static-first decision](../phase-5a4/11_CHARACTER_RENDERING_AND_ANIMATION_DECISION.md). Prefer transparent WebP. A reviewed PNG may fill a slot. Assets require alpha, 40–256 px square and ≤60 KiB encoded. Two 256 px RGBA buffers are 512 KiB of raw pixels before browser overhead. This is a bound on application slots, not a measurement of GPU memory.

Use native Image.decode, IntersectionObserver and CSS. No Live2D, canvas engine, shaders, imported rig, continuous loop or runtime dependency addition. A still cannot determine speech timing. Any more complex renderer needs new cost, accessibility and rights review.

# Character rendering and audio evaluation

## Decision proposed for 5A

Start with role-labeled text and approved original stills, add discrete expressions, then test layered 2D only where learners benefit. Keep advanced renderers optional and separately approved. No dependency, external renderer or benchmark was added. Estimates are relative to the existing Next.js client and require measurement. Review the [asset policy](PHASE_5_ASSET_AND_LICENSING_POLICY.md) at every tier.

| Candidate | Integration and maintenance | Transfer and GPU | Browser, mobile and accessible fallback | Rights review |
|---|---|---|---|---|
| Static portraits | Low. Reuse AgentPortrait with intrinsic sizes. | Small responsive image, no render loop. | Broad image support. Reserve space and keep role text. | Original art, variants and embedding rights. |
| Swapped expressions | Low to medium. Maintain a finite expression atlas and fallback. | More images, lazy decode on demand. | Avoid flashes on slow networks. Freeze in reduced motion. | Each expression and edit cleared. |
| Layered 2D | Medium. Align separate eyes, mouth and pose anchors. | Texture memory grows per layer. Limit compositing and stop while hidden. | DOM layers or canvas with parallel text. Test rotation, memory pressure and zoom. | Layer extraction, modification and export rights. |
| Live2D Cubism Web | High. SDK, Core, rig, texture and parameter mapping need ongoing compatibility checks. | Runtime plus models and WebGL work. Load only on opt-in. | Test context loss and low-power phones. Retain static fallback and visible transcript. | Proprietary Core and publication classification require review. |
| Compatible 2D asset workflow | High art and rig effort. Version layered source, export model metadata, textures and motion data. Validate against the chosen runtime. | Authoring files stay offline. Atlas resolution drives transfer. | Test baseline poses and clipping on touch devices. Export a separate still. | Authoring tools, model, runtime and redistribution checked independently. |
| VRM via three-vrm | High. Validate model version, expression mappings, skeleton and disposal. | Model, textures, shaders and animation can dominate mobile memory. | Check WebGL2 support, thermal behavior and context restoration. Prefer still on weak devices. | Review each model's metadata, additional terms and loader license. |
| Three.js alone | High. Explicit scene, timing, resize and disposal ownership. | WebGL2 renderer, scene assets and frame loop. | Detect graphics availability and suspend offscreen. Canvas carries no essential semantics. | Check pinned library, add-ons and model rights. |
| React Three Fiber | High. Adds React renderer coordination and peer-version checks to Three.js. | Additional JS. Test demand rendering with idle scenes. | Client-only boundary, no hydration dependency for reading. Same GPU fallback. | Review renderer and transitive licenses. |
| CSS transitions or Motion | Low for CSS, medium for library integration. Prefer existing CSS for focus and brief feedback. | No new library for CSS. Measure optional lazy Motion chunk. | Use opacity or transform sparingly. Reduced motion updates immediately. | Check selected package and feature terms before adoption. |
| Browser speech synthesis | Medium. Voice choice, permission policy and lifecycle vary by device. | No bundled voice model assumed. Avoid graphics dependencies. | Verify local voice availability. Always keep text and Stop. | Check voice terms and processing location. Never clone or imply endorsement. |
| Audio amplitude or timed visemes | Medium for envelope, high for phonetic alignment and authoring. | Sample owned playback at bounded cadence or use precomputed cues. | Pause with audio, no mouth movement when muted or reduced motion. | Rights for audio processing, synchronization and cue data. |

## Speech synchronization ladder

Use [utterance events](https://developer.mozilla.org/en-US/docs/Web/API/SpeechSynthesisUtterance) for speaking status. Word events do not establish phoneme timing or access to waveform samples. Check [voice locality](https://developer.mozilla.org/en-US/docs/Web/API/SpeechSynthesisVoice/localService) and fail to text when local processing cannot be established for private material. Never route narration through microphone or system recording.

Where a permitted playback stream is available, evaluate [Web Audio analysis](https://developer.mozilla.org/en-US/docs/Web/API/AnalyserNode) for smoothed amplitude and silence detection. Call this approximate mouth movement. Only claim viseme synchronization with authorized time-coded mouth shapes driven by the playback clock. Test pause, rate change, seek, cancellation and delayed callbacks. Discard audio-derived state on stop.

## Technical evidence and experiment

- [Cubism Web SDK](https://docs.live2d.com/en/cubism-sdk-manual/cubism-sdk-for-web/) and [publication terms](https://www.live2d.com/en/sdk/license/) require separate review of Core access and distribution category. Do not assume future pack support qualifies for standard terms.
- [VRM licensing](https://vrm.dev/en/licenses/1.0/) and [three-vrm](https://github.com/pixiv/three-vrm) address different layers. Check model metadata before import.
- [Three.js renderer](https://threejs.org/docs/pages/WebGLRenderer.html), [Fiber installation](https://r3f.docs.pmnd.rs/getting-started/installation) and [demand rendering](https://r3f.docs.pmnd.rs/advanced/scaling-performance) inform the GPU and React compatibility checks. Revalidate against locked React 19.3.0 and Next.js 16.4.6 if those versions remain current at the audit.
- [Motion bundle guidance](https://motion.dev/docs/react-reduce-bundle-size) motivates comparing lazy loading against CSS. Upstream numbers are not project measurements.

After review, establish text and still baselines. With identical synthetic lesson and device compare one and four visible identities, idle, narration, switching, failed loads and repeated navigation. Measure compressed JS and asset bytes separately, decoded texture memory, input delay, frame-time distribution, long tasks, layout movement, idle CPU and retained resources after disposal. Record browser build, device, theme and power conditions. Test desktop and low-end mobile with slow connectivity, no WebGL and reduced motion. Require agreed 5A budgets, no extra idle loop, usable text before graphics, no stale speech and a demonstrable instructional benefit. Record a rejection if evidence or rights are insufficient.

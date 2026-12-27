# 08 · Learner interfaces and frontend coupling

The upstream web tree uses Next.js route groups, components, feature controllers, hooks and transport modules. Local equivalents below live under [workspace components](../../apps/web/src/components/workspace). These are static observations and proposed checks. No page was rendered.

| Evidence | Interaction observed | Application fit and checks |
|---|---|---|
| S100, S101, S113 | LearningDashboard consumes sources, failed, loading and retry. SidebarShell distinguishes mobile navigation and has a busy state. | Adapt recovery choices in shell.tsx. Verify focus after drawer close, active destination, first-use empty state and deep links. |
| S088–092 | Start command builder, acknowledgment and bounded sequence handling precede typed stream rendering and branch-aware messages. | Adapt stale-response guards to tutor-workspace.tsx. Restore a durable receipt after refresh. Avoid duplicate announcements and scroll jumps during reading. |
| S093, S115 | Search and staged persona choice plus group conversation UI. | Use an explicit Apply and Cancel with visible AI role and distinct unavailable state. Test keyboard, focus return and account changes. |
| S094–096, S114 | Annotation actions, locator navigation and PDF.js page sizing via ResizeObserver. | Prefer existing extracted text first. Keep selection and page address stable through zoom. Offer keyboard access without dragging. Measure memory for long PDFs before adding workers. |
| S097–099 | Figure context, index failure and version-specific controls. | Link to an authorized source preview with text fallback. Distinguish processing failure from withdrawal. No paths, provider logs or administrative controls. |
| S102, S112 | Selection hook and explicit notebook save. | Adapt a reference-first save action to notes-workspace.tsx. Preserve revision checks and focus after save failure. |
| S103 | Hook distinguishes initial load from refreshing an existing list. | Preserve a review position only within the same owner and query. Blank stale data on owner or permission changes. |
| S104 | Pre-hydration theme script reads stored preference. | Preserve system, dark and light choices and original white/red tokens. Validate CSP and no theme flash. |
| S105 | Rich Markdown composes plugins and loads math modules asynchronously. | Consider lazy formula rendering only after sanitization review. Require readable text and safe link protocols. Do not enable raw HTML or arbitrary embeds. |

A selected span should remain a visible learner choice, with document ID, page and verified location bound server-side. The current tutor accepts question text and selected document IDs. A precise range is a proposal requiring review. Keep loading, missing material, access denial and no-match distinct. Never synthesize a citation preview from unchecked answer text.

For 5A compare existing workflows at 320, 390, 768 and 1440 CSS pixels and both themes. Check 200% text sizing, screen-reader announcements, dialog containment and reduced motion. Record JS transfer, decoded page memory, interaction delay and scroll stability before any adoption. No upstream visual design or assets should be cloned. Retain [the design research plan](../PHASE_5_DESIGN_RESEARCH_PLAN.md).

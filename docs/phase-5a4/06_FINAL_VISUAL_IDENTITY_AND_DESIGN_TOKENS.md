# 06 · Academic design tokens for 5B

| Role | Light | Dark |
|---|---|---|
| Canvas | #F9F7F3 | #14171C |
| Paper | #FFFFFF | #1D222B |
| Inset | #F2EFEA | #292F39 |
| Ink | #211F23 | #F6F4F0 |
| Secondary | #59565D | #C4C7D0 |
| Decorative divider | #E5DFD9 | #383E48 |
| Essential edge | #807982 | #8C95A4 |
| Action and focus | #A31330 | #FF9DAA |
| On action | #FFFFFF | #390912 |
| Success | #15653B | #8DE4AC |
| Warning | #824900 | #FFD18A |
| Error | #982323 | #FFB1A8 |
| Information | #244D86 | #AECFFF |

Map into [global CSS](../../apps/web/src/app/globals.css) when authorized. Retain theme cookie, system preference and explicit override. Require regular text ≥4.5:1, large text and essential boundaries ≥3:1. Never use divider for input boundaries. Pair state with text. Use a 3px contrasting ring and 2px paper gap on focus, inverted against crimson. Verify actual compositing in both modes.

System sans, rem-based size/line at default root in pixels. Caption 14/20, UI 16/24, lesson 18/30, subhead 20/28, section 24/32, title 32/40, optional desktop 40/48. Weights 400, 600 and 700. Limit reading to 68ch. Tabular figures for timers. Space scale 4, 8, 12, 16, 24, 32, 48. At 64rem and up use 12 tracks, 32px gutters, optional 240px rail. From 48rem use eight and 24px. Below use four and 16px. Collapse earlier if content demands. Allow grid children to shrink and wrap.

Prefer one crimson primary per decision, outlined secondary and labelled quiet action. Destructive actions require specific verbs and confirmation. Minimum preferred control height 44px. Hover underline or outline, immediate pressed feedback, pending label, disabled reason. Radii 8 controls, 12 paper, 16 dialog. Flat reading surfaces with rules. Overlay shadow only 0 8px 24px black 14%. Use 20px coherent icons and explicit labels. Announce loading once, distinguish empty from failed reads, preserve safe input on retry. No motion required for meaning. Reduced motion removes transition and auto-scroll.

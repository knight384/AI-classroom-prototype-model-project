# 12 Cross Browser And Device Verification

Playwright Chromium production runs use disposable synthetic learners. System Chrome 159.0.8154.113 and Edge 159.0.4402.78 each passed the signed tutor picker smoke at 375×740 with touch emulation, rotating to 740×375 and reopening by keyboard. Initial channel run 1 pass, 1 failure, exit 1. Edge exited 0 before Playwright attached. Isolated Edge outside sandbox passed 1, exit 0. No cause established. These are Chromium-family results. Compatible Firefox and WebKit bundles unavailable. No browser installation.

## Owner device protocol

1. Use an isolated synthetic fixture on an approved test environment. Record build, OS, browser, AT version, input method, viewport, theme and actual result. Do not share cookies or private records.
2. Windows Chrome and Edge with NVDA or Narrator: at 1280 wide use real 200% and 400% browser zoom. Tab and Shift+Tab through skip, navigation, guide search, filters, page change, radio choice and Escape. Expect visible focus, one return target and no page sideways scroll. Check forced colors.
3. On iPhone Safari with VoiceOver and Android Chrome with TalkBack use enlarged system text and reduced motion. Swipe through headings and landmarks. Rotate with a drawer open, type with software keyboard, activate controls by double tap. Check field errors are associated, controls remain reachable and no text is cut off.
4. Open a cited page, edit notes, withdraw the source during narration, step through a diagram, rate a card and reload a mock. Expect short announcements, no stale audio, readable data, retained selection and server deadline, no answer disclosure. Confirm final submission once. Record failures by step and repeat on keyboard-only tablet and Firefox when available.

Physical, non-Chromium and AT acceptance outstanding.

Separate Chrome login zoom probe passed at 200% and 400% with the email field focused. See [metrics](03_RESPONSIVE_LAYOUT_AND_REFLOW_REMEDIATION.md).

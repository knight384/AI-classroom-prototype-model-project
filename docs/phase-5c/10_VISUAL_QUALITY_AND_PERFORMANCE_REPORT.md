# 10 Visual Quality And Performance Report

## Capture conditions

Windows loopback, Next production builds, Chromium default scale 1, system fonts, synthetic account with empty history, signed gateway and isolated databases. No network shaping. Desktop 1440×900 and separate constrained 390×844 viewport with 4× CDP CPU slowdown. A fresh browser context with authenticated storage per trial. Each of 20 dashboard loads per configuration was followed by Browse topics using alternating click and Enter. Cold refers to browser cache. Server caches and concurrent host load were uncontrolled.

Local raw files in sibling work/g2-review (signedEntry, signedPhone) and work/c-final (signedDesktopFinal, signedPhoneFinal). Median averages the middle pair. Upper percentiles use nearest rank. Times in ms, shift unitless. Requests include page requests and prefetch through the journey, excluding out-of-page gzip probes. Warm measures captured click to observed heading and enabled Ohm start, including automation overhead. Input measures Chromium first-input duration, a limited first interaction sample. It cannot establish full INP. LCP samples use buffered entries up to interaction. Shift sums observed entries without recent input. Synthetic emulation cannot certify real device or field performance.

## Findings during development

Historical desktop p75 LCP 88ms and warm 66.4ms, shift 0.0158 and 193476 bytes were reference observations. Initial 5C desktop p75 was 120ms and 81.5ms with 0.0035 shift. The first constrained run had 29 requests, p75 LCP 1952ms, warm 335.5ms, and worst shift 0.1035. Two layout probes measured the overview growing from 158px to 312px. Study tools moved from y337 to y491. This alone produced 0.100615 shift. Reserved 19.5rem for pending history and disabled speculative navigation for secondary tools and All activity. No artificial delays.

## Matched trials

| Profile | Metric | Median | p75 | p95 | Worst |
|---|---|---:|---:|---:|---:|
| 5G.2 | lcp  (20) | 130 | 136 | 152 | 152 |
| 5G.2 | load  (20) | 162.2 | 171.7 | 219.9 | 232 |
| 5G.2 | warm  (20) | 82.85 | 94.7 | 104.6 | 129.3 |
| 5G.2 | shift  (20) | 0.0142 | 0.0158 | 0.0158 | 0.0158 |
| 5G.2 | requests  (20) | 37 | 37 | 37 | 37 |
| 5G.2 | input keyboard (10) | 8 | 16 | 24 | 24 |
| 5G.2 | input pointer (10) | 24 | 24 | 32 | 32 |
| 5G.2 | warm keyboard (10) | 80.1 | 92.2 | 97.9 | 97.9 |
| 5G.2 | warm pointer (10) | 85 | 99.6 | 129.3 | 129.3 |
| 5C | lcp  (20) | 82 | 88 | 92 | 104 |
| 5C | load  (20) | 110.05 | 117.1 | 127 | 129.3 |
| 5C | warm  (20) | 65.15 | 66.4 | 73.2 | 73.7 |
| 5C | shift  (20) | 0.0018 | 0.0018 | 0.0018 | 0.0018 |
| 5C | requests  (20) | 37 | 37 | 37 | 37 |
| 5C | input keyboard (10) | 8 | 16 | 16 | 16 |
| 5C | input pointer (10) | 24 | 24 | 24 | 24 |
| 5C | warm keyboard (10) | 60.5 | 67 | 73.7 | 73.7 |
| 5C | warm pointer (10) | 65.75 | 66.4 | 73.2 | 73.2 |
| 5G.2 phone | lcp  (20) | 404 | 512 | 556 | 608 |
| 5G.2 phone | load  (20) | 919.45 | 1047.3 | 1185.3 | 1257.4 |
| 5G.2 phone | warm  (20) | 288.8 | 485.3 | 538.6 | 550.1 |
| 5G.2 phone | shift  (20) | 0.0276 | 0.0276 | 0.0305 | 0.0305 |
| 5G.2 phone | requests  (20) | 17 | 17 | 17 | 17 |
| 5G.2 phone | input keyboard (10) | 44 | 64 | 80 | 80 |
| 5G.2 phone | input pointer (10) | 56 | 88 | 96 | 96 |
| 5G.2 phone | warm keyboard (10) | 310.5 | 511.5 | 550.1 | 550.1 |
| 5G.2 phone | warm pointer (10) | 288.8 | 409.6 | 538.6 | 538.6 |
| 5C phone | lcp  (20) | 1256 | 1324 | 1548 | 1804 |
| 5C phone | load  (20) | 559.1 | 589.5 | 709.7 | 713.3 |
| 5C phone | warm  (20) | 238.45 | 265.3 | 373.2 | 523.6 |
| 5C phone | shift  (20) | 0 | 0 | 0 | 0 |
| 5C phone | requests  (20) | 17 | 17 | 17 | 17 |
| 5C phone | input keyboard (10) | 28 | 32 | 32 | 32 |
| 5C phone | input pointer (10) | 52 | 80 | 104 | 104 |
| 5C phone | warm keyboard (10) | 226.85 | 254 | 317.3 | 317.3 |
| 5C phone | warm pointer (10) | 258.85 | 297.3 | 523.6 | 523.6 |

## Initial script bytes

Sum of individually gzip-compressed unique external initial script bodies, measured once per route from dashboard script sources or route HTML. Excludes inline markup, later imports and CSS. The growth limit is 15360 bytes per route.

| Route | Baseline | Final | Change |
|---|---:|---:|---:|
| / | 178151 | 178151 | +0 |
| /account | 189760 | 189800 | +40 |
| /classroom | 193476 | 193794 | +318 |
| /study | 194505 | 194545 | +40 |
| /tutor | 196322 | 196362 | +40 |
| /notes | 194776 | 194816 | +40 |
| /visuals | 198227 | 198267 | +40 |
| /flashcards | 199509 | 199549 | +40 |
| /exams | 194913 | 194953 | +40 |
| /exams/mock | 194278 | 194318 | +40 |
| /history | 192965 | 193005 | +40 |
| /memory | 194569 | 194609 | +40 |
| /dashboard | 193476 | 193794 | +318 |

## Disposition

Desktop and constrained viewport p75 met local LCP, load and warm budgets. Peak absolute shift met 0.10. Growth was at most 318 compressed bytes. The constrained baseline missed the 1s load budget. Final phone LCP regressed from 512 to 1324ms at p75 despite meeting 2500ms. Loading the main text after authorized history resolves may move the largest paint later. Attribution is unconfirmed. The slowest warm phone navigation was 523.6ms. Preserve this risk for repeated profiling with element attribution and populated history before acceptance. The new empty-state result cannot predict shift with multiple active lessons.

Desktop and phone baseline processes exited 0 in 23.304s and 73.250s. Final processes exited 0 in 16.394s and 47.574s. The approved paper, crimson bookmark, single dominant action and grouped tools are visible in the [capture index](SCREENSHOT_MANIFEST.md). Physical-device performance, full INP, screen-reader usability, profiler and heap work remain open. No production performance acceptance.

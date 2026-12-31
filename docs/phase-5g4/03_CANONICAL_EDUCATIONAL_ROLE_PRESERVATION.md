# 03 Canonical Educational Role Preservation

| Canonical role | Display source and boundary |
|---|---|
| Teacher | lesson-reader.tsx displays the authorized explanation and existing replies. No restyling of facts. |
| Classmate | Only returned questions are displayed, with a separate Teacher label for a real reply. |
| Quiz Master | assessment.tsx retains validated questions and local choices. No pre-submission key or guide-generated answer. |
| Tracker | assessment-results.tsx renders accepted deterministic results, tentative findings and recorded retests. No recall-based resolution. |

content.tsx uses data-agent-role on the canonical label and keeps the icon decorative. Switching updates current presentation independently of contribution identity. No broadening of classroom authority or new adaptation mechanism. Teacher first, parallel work, joined assessment, durable receipts and one graph worker per database remain mandatory.

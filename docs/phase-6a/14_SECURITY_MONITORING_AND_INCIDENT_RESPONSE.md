# Monitoring and response requirements

**R12–R15.** A/http/main.py:145–166 emits server request ID, timestamp, method and status. A/observability.py:30–49 limits operational outcome strings and measures duration. apps/web/next.config.ts filters selected request logs. These are not evidence of an end-to-end tamper-resistant audit trail. Verify reverse proxy, identity provider, database, trace and crash sinks independently.

| Event class | Safe fields beyond common envelope | Proposed response |
|---|---|---|
| Auth failures, recovery, session change | Flow and coarse outcome, rotating correlation alias if approved | Identity lead checks trends and provider availability, contains confirmed compromise |
| Owner denials, stale generation | Resource class, stage and reason code | Security lead distinguishes routine stale state from isolation incidents |
| Upload refusal or quarantine | Declared category, size band, policy version | Processing owner suspends affected parser and preserves withdrawal |
| Throttling, inference and saturation | Route class, decision, aggregate token band, queue age, retry counts | Operations limits new expensive work and preserves submissions |
| Unusual jobs, backup access, role or secret changes | Approved operator alias, change ticket, generation outcome | Independent review of authorization, key custody and restore readiness |

Use UTC, service and build, generated correlation ID, event enum, severity and result. Exclude credentials, session material, direct learner identifiers, query strings, filenames, private content, questions, answers and raw exceptions. Reject unknown fields, sanitize delimiters, sample noisy signals and preserve incident counters. Restrict access, separate writers from reviewers and use append-only integrity-protected storage with gap detection. Approve minimum retention and explicit legal holds. Test deletion, access logs and alerts for collector failure.

Critical confirmed disclosure, unauthorized grading or key compromise requires immediate private escalation and containment. High repeated abnormal activity or unavailable controls requires on-call triage. Routine isolated denials inform baselines. Define alert thresholds and response objectives with the owner before activation. Preserve minimal evidence, isolate affected functions, rotate affected keys under approval, restore verified data, replay withdrawal obligations, validate ownership and obtain independent return-to-service approval. Rehearse with a local sink. No external alert sent.

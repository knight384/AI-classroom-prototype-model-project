# 04 Object And Property Level Authorization

The OpenAPI inventory identifies each operation's write contract and top-level response. DomainModel forbids extra fields. Raw upload uses typed headers and bounded binary data. Never map a client dictionary wholesale to a model. The contract tests submit owner/account/grade/deadline/lease/epoch/state properties alongside otherwise valid deck and conversation creates. Both engines reject them with 422. Unknown owner hints on list reads cannot change result ownership. Supplying a UUID alone grants nothing.

Two principals create separate rows even with identical command keys. Each sees its own marker. Title and delete requests against the other and absent IDs return 404 without the marker. Nested card edits verify both the parent and child. Other resources may use an empty owner-scoped collection or an unavailable projection. Preserve these semantics. No claim of constant-time denials. See [coverage limits](23_AUTHORIZATION_SECURITY_REGRESSION_MATRIX.md).

## Recursive OpenAPI check

Traversing component references from every protected request body reached 34 schemas with 33 object definitions. All 33 declare additionalProperties false. Standard and adjusted setup accept policy_version as a concurrency precondition, not a permission to change server policy. No input object declared owner, owner_id, account_status, learner_id, memory_epoch, lease_owner, lease_until, grade, deadline, correct_answer, correct_index or answer_key.

Successful response references reached 90 schemas with 87 object definitions. PreferenceView alone omits explicit additionalProperties false and declares revision, settings and unavailable. Verify that projection on changes. LearnerAccount exposes its own learner_id, mock exam summaries and views expose deadlines, and setup versions remain visible. The named-property check found no response fields for owner_id, access_token, refresh_token, password, private_key, lease_owner or lease_until. Static names cannot establish semantic safety of free text or lifecycle-correct release of results.

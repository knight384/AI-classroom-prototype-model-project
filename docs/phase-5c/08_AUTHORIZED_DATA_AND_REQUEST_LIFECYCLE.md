# 08 Authorized Data And Request Lifecycle

The authenticated dashboard uses the existing same-origin classroom client. The server verifies the subject and the backend scopes history. Neither learner ID nor tokens are supplied by the dashboard. Two independent effects fetch topics and lessons with limit 5. Each effect aborts on invalidation, checks the signal before committing and owns its retry counter. Only dashboard mounts read recent lessons.

No fan-out to individual lesson contents or study resources. The history link handles older pages. No new caches, endpoints, migrations or persistent state. Classroom grading, receipts, lexical retrieval, memory epochs, withdrawal and checkpoint ownership remain in their existing services. Keep one graph worker per database.

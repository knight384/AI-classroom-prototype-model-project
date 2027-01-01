# 16 Final Artifact And Dependency Manifest

Local candidate from b1397ced0317ae809ed45e4f97f6ef668ca86059 plus the uncommitted changes in this report. File SHA-256 below covers the exact selected inputs on disk. No OCI image, registry digest, release tag, scan or SBOM is asserted. Regenerate after any change.

| Input | SHA-256 |
|---|---|
| apps/api/pyproject.toml | 1d76cd585a9df713e1318f43fccb5d43aaea180627eac8187034ebb044da34d9 |
| apps/api/uv.lock | a9641687952567c848bbce576d49b8cc8a4d8aefc787e1c1f50d7ff389ad8ce5 |
| apps/api/openapi.json | 3575f524e88dae4c84c175e0a3004092431e0d055115311b80c5ddce16c7f3ee |
| apps/web/package.json | 095e9e56ad3483d5c55cd6b012e130014f0c56851f1c9e57e9a7ea0d636920c5 |
| apps/web/package-lock.json | e050733599544535bf66574580c8dae9b260ebd3d1426a595c2bc6a27ac81427 |
| infra/staging/api.Dockerfile | 14b14d98ff0370f2be23874d3c44b090637a0cdde09a0be075043a7c0c832e6e |
| infra/staging/web.Dockerfile | e4502577a4646a45f98f4f2f87877d56012a4840e3ae1b16c396715ba4de807a |
| apps/web/src/lib/portrait-pack.json | 135224cc108ea20647a980d473b9d6e6de55fea51c7585391db6cb2bd2f508b1 |
| apps/web/src/components/workspace/mock-exams.tsx | 88e6680ba5d37bb02d28f0b03d3f2a79122354d784e3356f9043e7cf438d8e69 |
| apps/web/tests/integration/mock-exams.spec.ts | 310a60fcce562cd8aed041a4ef72b7ee36c1dd3a40cfab17dca0d4d0377f85ab |
| apps/api/tests/test_mock_exams.py | a45ea0e2983f157d542abfeba2e81a240c73025bad0aeb8746d5555b67811a1b |
| apps/web/src/components/workspace/study-library.tsx | 4dc880978a7837768bfc6022daab40a30bc1218edd8cc83c6fd66881558b5d7a |
| apps/web/tests/integration/study-library.spec.ts | 3e23f41a5101d0b823ed944b041f89de57561671c19aea31dcc1f6bd04406817 |

Python 3.12.14, uv 0.12.21, Node 24.15.0, npm 11.12.1. No package changes. The production build uses the installed lock-backed toolchain. No new renderer, inference service or caching layer.

### Build stages from the pinned Dockerfiles

```text
FROM ghcr.io/astral-sh/uv:0.12.21@sha256:a7aed3216253ee804de3e2d8afa5073baa1a177335345d43845cd4165e43b711 AS uv
FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
FROM node:24.15.0-bookworm-slim@sha256:4e6b70dd6cbfc88c8157ba19aa3d9f9cce6ba4703576d55459e45efcbc9c5f5d AS build
FROM node:24.15.0-bookworm-slim@sha256:4e6b70dd6cbfc88c8157ba19aa3d9f9cce6ba4703576d55459e45efcbc9c5f5d
```

## Bounded pass input addendum

Additional candidate input apps/web/src/app/globals.css SHA-256 `d70a8bdb450ec16f6746445bf43a966233af1b010eb293203c298fd830a99d48`. Production build used an isolated source copy and existing locked dependencies. No dependency or backend change. Scratch servers, disposable stores, test helpers and review captures stay outside Git.

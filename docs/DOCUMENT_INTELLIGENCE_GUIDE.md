# Private study document intake

The first Phase 3I checkpoint supports authenticated UTF-8 plain text and text-bearing PDFs through the FastAPI study endpoints. Use an active synthetic learner and an isolated database for testing. Apply Alembic revision 0006_private_study_documents before calling these endpoints.

| Method | Path | Contract |
| --- | --- | --- |
| POST | /v1/study/documents | Raw text/plain or application/pdf bytes and an X-Document-Name header with the matching extension. Returns metadata on successful extraction. Replaying identical bytes for the same owner returns the existing ID. |
| GET | /v1/study/documents | Returns up to 20 metadata records for the verified owner. |
| GET | /v1/study/documents/{document}/pages/{number} | Returns UTF-8 text for a one-based page number. Plain-text documents use page 1. |
| DELETE | /v1/study/documents/{document} | Removes the original and its extracted pages in one database transaction. |

Names are display metadata. The server generates IDs and stores original bytes and text in a private database row. No filesystem path comes from an upload, and no route serves the original PDF. Use encrypted, access-controlled database storage and an approved backup policy before staging real material. Document deletion concerns live data. Existing backup retention remains subject to approval.

Uploads are bounded to 2 MiB, 32 PDF pages and 60,000 extracted characters. The service accepts up to 20 documents per learner and two active intake requests per API process. PDF extraction runs in a separate process with limited decompression, a 15-second deadline and an address-space limit on supported Unix hosts. The Windows process has input, stream, output and time bounds. Encrypted, malformed and image-only PDFs are refused. The API commits only after successful extraction, so an interrupted or failed attempt leaves no partially visible document and can be retried. Processing currently happens during the request. Deployments need independent capacity and latency review before exposing this path to students. [pypdf security configuration](https://pypdf.readthedocs.io/en/7.2.0/user/security.html)

The learner gateway and library UI are next. Asynchronous processing status, a replaceable object-storage adapter, expiration rules, deterministic segment retrieval, tutor conversations, source citations and notes remain part of Phase 3I. Future retrieval must filter by verified owner before passing excerpts to a model, and treat uploaded text as untrusted reference material.
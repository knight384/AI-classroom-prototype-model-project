# Archive and resource protection · 6F

**R07.** General ZIP is unsupported. DOCX and PPTX are ZIP packages. PDF has internally compressed streams. Treat any future office or ebook proposal as a new parser review.

| Evidence | Existing bound | Outstanding requirement |
|---|---|---|
| A/study_office.py:18–63 | 256 entries, 12 MiB declared aggregate, unique names, selected XML reads ≤2 MiB each. Ratio above 200 rejected for entries ≥65,536 bytes | Account for actual cumulative bytes and work independently of declared metadata. Test small-entry and aggregate limits |
| Same module:50–102 | Reject absolute, parent, colon and backslash paths, encrypted entries, unsupported compression and VBA project names. Selected XML only, no filesystem unpack or recursive expansion | Keep nested expansion depth zero. Explicitly reject links, devices, special entries, ambiguous names, active or external content by policy. No external resolution |
| A/study_extract.py:12–56 | Strict PDF, no encrypted files, 20,000 xref stream entry ceiling, selected decoder limits 2 MiB and work 8 MiB. Up to 32 pages and 60,000 text characters | Bound document-wide CPU, memory, output and scratch independently. Confirm decoder coverage by release |
| A/document_processing.py:36–58 and A/study_extract.py:49–54 | 15 s wall time and non-Windows 256 MiB address-space limit | Windows equivalent unverified. Enforce process tree termination, OS resource envelope, no egress, ephemeral disk ceiling and crash cleanup |

6E owns intake and verdict. 6F owns byte accounting and confinement, including scanner decompression. Prefer in-memory selective reads. If future scratch is essential require private per-job space and cleanup on cancellation and restart. Use tiny synthetic packages, simulated counters just below, at and above policy, mocked timeouts and interrupted jobs. Verify no partial publication or residual files. No destructive expansion tests.

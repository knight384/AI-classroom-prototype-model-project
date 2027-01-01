# Verification references and control mapping

Proposed baseline [ASVS 5.0.0](https://owasp.org/www-project-application-security-verification-standard/), published 30 May 2025. Review applicable Level 1 and 2 controls for Level 2 suitability. This is a family crosswalk, not a control-by-control pass. Before acceptance freeze the [versioned source](https://github.com/OWASP/ASVS/tree/v5.0.0/5.0/en), enumerate applicable requirement IDs with rationale for exclusions, test owner, build and result. Consider higher assurance separately for operator MFA, signing and recovery keys, cross-tenant isolation, irreversible deletion and grading integrity.

| ASVS area | Web 2025 / API 2023 / LLM 2025 risks | Local trace | Required proof |
|---|---|---|---|
| Authentication, session, self-contained tokens | A07, API2 | R01–03, 06 | Provider and browser lifecycle |
| Authorization, business rules | A01, API1/3/5/6, LLM06 | R04/08/11, 07 | Owner, projection and replay tests |
| API configuration and safe failure | A02/06/10, API4/8/9/10 | R05/10/16, 02/09 | Inventory, cost and overload policy |
| Encoding, file handling and validation | A05, API4, LLM01/05 | R06/07/09, 10–12 | Parser, rendering and withdrawal fixtures |
| Data protection and communications | A04, API3, LLM02/07 | R08/12/14, 08 | Encryption, deletion, minimum context |
| Architecture and integrity | A03/08, LLM03/09/10 | R09–11/13/15, 12/13 | Provenance, grading and inference budgets |
| Logging and error handling | A09/10 | R14/15, 14 | Redaction and incident rehearsal |

Publication evidence uses the precision available from the reviewed sources. Date of local review 2027-01-01 by workstation clock. Web and API edition years below are not inferred release days.

* [OWASP Web Top 10](https://owasp.org/Top10/2025/) 2025 and [API Top 10](https://owasp.org/API-Security/editions/2023/en/0x11-t10/) 2023. Use for risk coverage, including [object authorization](https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/) and [consumption](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/).
* [GenAI Top 10 for LLM Applications 2025](https://genai.owasp.org/resource/owasp-top-10-for-llm-applications-2025/) dated 17 November 2024. [Risk list](https://genai.owasp.org/llm-top-10/) covers instruction boundaries, agency, misinformation and cost. Training-pipeline and vector-specific testing requires future scope review.
* Living guidance, no fixed publication date verified for the applicable revisions. [Authentication](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html), [sessions](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html) and [uploads](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html) inform recovery, cookies and layered intake.
* Supabase managed [sessions](https://supabase.com/docs/guides/auth/sessions), [sign-out](https://supabase.com/docs/guides/auth/signout), [rate limits](https://supabase.com/docs/guides/auth/rate-limits), [MFA](https://supabase.com/docs/guides/auth/auth-mfa) and [experimental passkeys](https://supabase.com/docs/guides/auth/passkeys). Verify tenant and SDK support separately. Local SSR 0.12.7, supabase-js 2.120.0.
* Rolling framework guidance for local Next 16.4.6 [authentication](https://nextjs.org/docs/app/guides/authentication), FastAPI 0.165.0 [CORS](https://fastapi.tiangolo.com/tutorial/cors/) and [documentation exposure](https://fastapi.tiangolo.com/tutorial/metadata/). [PostgreSQL 18 policies](https://www.postgresql.org/docs/18/ddl-rowsecurity.html), [SQLite defense](https://sqlite.org/security.html), [GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use) and [Docker builds](https://docs.docker.com/build/building/best-practices/) inform roles and build integrity. Specific revision publication dates unverified.

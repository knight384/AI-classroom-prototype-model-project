# 26 Owasp Requirement Traceability Matrix

## Proposed ASVS 5.0.0 Level 2 crosswalk

| Family | API Top 10 (2023) | Risk and evidence | Open |
|---|---|---|---|
| V6 authentication, V7 session, V9 tokens | API2 | R01–03, 03 and 05, 75-route gate | Managed provider, logout, MFA and abuse controls |
| V8 authorization, V2 business logic | API1, API3, API5, API6 | R04, R08 and R11, 02–12 and 23, nested objects, epochs and grading | Independent route and property review |
| V1 injection, V4 API, V5 files | API4, API8, API9 | 02, 06 and 15, bound operations and restricted projections | Malware, archive limits, availability |
| V11 cryptography, V12 communications, V14 data protection | API3, API8 | R12, R14 and R15, 13–21 | Operator privileges, retention approval and recovery |
| V15 architecture, V16 logging | API8, API10 | 12, 20 and 27, worker and recovery boundaries | Provider trust, telemetry and incident drills |

Family mapping only. No individual-control certification, legislative finding or general assurance. API7 and broader provider testing remain separate. Sources consulted 2027-01-01, OWASP living cheat sheets, PostgreSQL 18, SQLite 3 and Supabase current guides.

- https://owasp.org/www-project-application-security-verification-standard/
- https://owasp.org/API-Security/editions/2023/en/0x11-t10/
- https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html
- https://cheatsheetseries.owasp.org/cheatsheets/Insecure_Direct_Object_Reference_Prevention_Cheat_Sheet.html
- https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html
- https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html
- https://www.postgresql.org/docs/18/ddl-rowsecurity.html
- https://www.postgresql.org/docs/18/user-manag.html
- https://www.postgresql.org/docs/18/ddl-priv.html
- https://www.postgresql.org/docs/18/sql-set.html
- https://www.sqlite.org/foreignkeys.html
- https://www.sqlite.org/lang_transaction.html
- https://supabase.com/docs/guides/auth/jwts
- https://supabase.com/docs/guides/database/postgres/row-level-security

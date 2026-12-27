# Evaluation and JSON

Call evaluate(cases, adapter, adapter_id=..., config=Config(), timings=optional_list). Adapter takes Query and returns Response, explicit denial or None for missing. The synthetic adapter snapshots a case-ID mapping. Reject duplicate IDs and empty suites. Process sequentially by case ID. Only use trusted local adapters. TimeoutError is classified, no hard timeout imposed.

Report e1-v1 contains adapter alias, SHA-256 of validated cases ordered by ID, configuration, ordered results, summary and limitations. Keep nested array order fixed. External source bodies and adapter results are outside this digest. Use model_dump_json, Report.model_validate_json and Report.model_json_schema. Only synthetic case and adapter labels may be supplied. No query text, passage body, owner field, exception details or timings in output. Optional elapsed seconds include scoring and remain separate in case order.

ranked, empty and denied indicate completed operations. Missing, invalid, error, timeout, unexpected_denial and expected_denial (missing required denial) count as failures. Malformed envelopes may lack trustworthy slot counts. Valid hits on abstention cases fail policy accuracy separately. CLI success means report generation succeeded.

# Document retrieval and citation grounding

Select up to five ready private files or open the existing document handoff. Use a visible question for selected text or a note excerpt. Use the underlying ready document for evidence. Notes and arbitrary pasted text do not become authoritative page citations. No new note ingestion or silent source attachment.

Lexical retrieval is unchanged. With no match the service abstains before generation. A model can signal insufficient evidence. The server replaces its output with fixed clarification and rejects conflicting citations. Only supplied indices can map to stored page, offset and text. A missing citation on an ordinary sourced answer fails. Index validation cannot establish entailment or detect every invented claim. Preserve E3 lexical abstention limitations and withdrawal checks.

<!-- g3-remediation -->
## Mandatory remediation

A conflict declaration needs citations from at least two distinct documents. The server substitutes an uncertainty message and retains both source previews. Ambiguity can use the existing insufficient-evidence branch. Undeclared semantic conflicts are not automatically detectable.

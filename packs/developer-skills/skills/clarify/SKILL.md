---
name: clarify
description: Explain material requirement and planning decisions with source evidence and concrete examples during request reviews or plan preparation. Use for unclear questions or unresolved choices rather than a complete review or implementation.
---

# Clarify

Write responses in English, including for Tagalog or Bisaya requests. Preserve original quotations, code, identifiers and application content when accuracy requires their source language.

Turn an unclear review or planning question into a decision the user can understand and answer. Work standalone on supplied material or alongside an explicitly selected review/planning workflow. Do not require another skill to clarify a question.

## Inputs and scope

Codex uses `$clarify`; Claude Code and Antigravity CLI use `/clarify` in agent chat. Accept natural-language requests with pasted questions, identified conversation context, or an accessible document path and target project. Bare invocation uses one unambiguous current question set; otherwise ask for the missing subject. Ask which source/project when ambiguous. Resolve relative paths against the selected project; report missing or unreadable sources rather than substituting another source. A natural help request explains use without project inspection.

Support explaining existing questions, identifying material unresolved decisions in a bounded requirement/plan, narrowing to named request/question IDs, and revising the explanation after answers or corrections. These actions combine naturally; a narrower scope takes precedence. There are no subcommands, flags, automatic execution mode, scheduler, or standalone save operation. Reject unknown flags instead of borrowing another skill's options.

## Trace before asking

1. Preserve existing request IDs, question IDs, source wording, scope, answers and provenance. Reuse an existing question instead of creating a second record for the same decision. Do not invent requirement IDs that look source-assigned; use local question labels when no IDs exist.
2. Inspect only evidence relevant to the question: form headings/notes, document pages, spreadsheet sheets/cells, actual models, validations, report queries, status transitions and applicable tests. Follow the value from entry/storage through calculation, grouping and display when relevant. A field name alone does not prove the organization's real unit or policy. Mark inherited statements, inspected source and runtime evidence separately. Do not claim supplied paths or citations were verified unless opened in this run; label inaccessible evidence and uncertainty precisely.
3. Resolve what the evidence already answers. Withdraw a question based on a false premise and explain the correction. Ask only about a material remaining interpretation, policy, missing fact or accountable owner. Routine reversible implementation choices do not need a questionnaire. If nothing remains, say no decision is needed and give the evidence.
4. Separate facts to obtain from choices the user can make. Unknown units, identities, assignments and external rules remain unknown until supplied or verified. A recommended owner can collect missing facts, but assigning that owner does not supply the facts or satisfy a deployment prerequisite.

## Explain each decision

Use a concise numbered block with a plain-language title and existing request/question references. Include only what helps the user decide:

- **Basis:** The relevant source wording and locator, current behavior and evidence limit. Use a real file/line, physical PDF page, or workbook/sheet/cell when available. Keep proposed behavior distinct from observed behavior.
- **Meaning and consequence:** Explain why an answer matters. Use a small hypothetical example when alternatives would otherwise be hard to distinguish; label invented quantities, people and times as examples. State each alternative's resulting output or workflow, not just its technical name.
- **Options and recommendation:** Offer the actual feasible choices with tradeoffs. Recommend one only when the source or workflow supports it and explain why. For factual gaps, ask for the fact or its verification owner instead of recommending a fabricated value. Allow a custom answer; do not force a binary choice where more possibilities are supported.
- **Your decision:** End with the exact answer needed, including unit, grouping, trigger, responsible role or affected scope as appropriate. Mark a question optional if existing scope can safely proceed without its answer; explain the behavior retained in that case.

Do not force labels or an example into every block if clear prose is shorter. Preserve the distinction between these commonly conflated decisions when relevant:

- Which recorded categories a total includes versus estimating consumption or introducing a formula.
- Quantity unit versus field name, display label and data migration. Never relabel historical units or invent conversions; identify the need for a valid conversion or preservation rule.
- Report grouping versus participating people and the responsible preparer/signatory. A single signature field does not prove only one participant is allowed.
- Missing real approver assignments versus who maintains and verifies them. Never guess identities or authorize routing through an unverified fallback.
- Operational completion versus paperwork submission and payment. A report classification may be derived from existing events; do not imply that a new persisted status or transition is already required.

For example, if a supplied form has one Oil Used column and inspected records separate engine and gear oil: explain that hypothetical entries of 2 litres engine oil and 1 litre gear oil produce either 2 or 3 litres depending on inclusion. Ask which categories belong in the column. This is an inclusion decision, not a consumption estimate. Do not carry this domain or either answer into unrelated projects as policy.

## Answers and review/planning integration

Use the host's question interface where useful, keeping related questions manageable. Continue independent work while waiting. In standalone use, unanswered questions stay pending; a recommendation, silence or generic continuation is not a selected answer. Accept explicit answers, custom choices, corrections or deferral; check conflicts against the source and prior answers, then describe affected acceptance criteria and dependencies. Stop only dependent work for unresolved material choices.

When paired with request-review, plan-review or implementation-plan, read the selected installed skill before relying on its interface. Keep its scope, report format, decision records, default rules, artifact ownership and action checkpoints. Add clearer explanations to its questions rather than replacing the review or creating a parallel state system. Do not newly apply defaults through clarification; preserve already recorded default-versus-user provenance. An explain-only request does not re-investigate a whole review or change its scope. If the companion is unavailable, provide usable clarification in chat and report the limitation.

Return the clarified questions or updated answers with their source IDs, provenance, pending facts, affected acceptance checks and next decision as relevant. A clarification answer settles only its stated choice; it does not authorize application edits, plan replacement, commits, installation, deployment or external messages. Do not automatically invoke another workflow after clarification.

## Generated artifacts

This skill returns chat only and creates no files, folders, ignore rules or independent state. Follow-ups resume the identified conversation question set; a fresh session needs the prior questions, evidence and answers supplied again. If a user requests persistence, use an explicitly selected owning review/planning workflow and its inspected storage/resume contract, or provide a copyable handoff in chat if unavailable. Never write into the installed skill directory or silently update a saved review/plan. Application source and existing reports remain unchanged by clarification itself.

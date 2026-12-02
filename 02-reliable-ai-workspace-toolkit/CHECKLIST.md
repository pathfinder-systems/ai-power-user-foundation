# AI Workspace Reliability Checklist

## Workspace entry points

- [ ] The workspace has a clear top-level README.
- [ ] Global agent instructions are concise.
- [ ] Each active project has a local entry point.
- [ ] Current project status is easy to locate.
- [ ] Archive locations are clearly marked.

## Routing

- [ ] Referenced paths exist.
- [ ] Important sources have an incoming route.
- [ ] Routes identify canonical sources.
- [ ] Routes do not duplicate entire documents.
- [ ] Renamed or moved files have updated references.
- [ ] External repositories or systems are registered.

## Source authority

- [ ] Schemas and contracts have named authorities.
- [ ] Policies have effective dates.
- [ ] Generated outputs are distinguished from approved records.
- [ ] Live data and cached data are distinguishable.
- [ ] Conflict precedence is documented.
- [ ] Deprecated sources identify their replacements.

## Context placement

- [ ] Global context contains only broadly reusable rules.
- [ ] Project details live with the project.
- [ ] Task-specific information is not permanent by default.
- [ ] Large transcripts are retrieved selectively.
- [ ] Operational outputs are separate from contracts.
- [ ] Historical material cannot appear current.

## Freshness and automation

- [ ] Time-sensitive sources define freshness.
- [ ] Recurring jobs expose last success.
- [ ] Failed jobs are visible.
- [ ] Automated ingestion deduplicates.
- [ ] Automated outputs have a destination and owner.
- [ ] Stale feeds do not silently remain “current.”

## Artifact lineage

- [ ] Important outputs identify source inputs.
- [ ] Important outputs identify date and version.
- [ ] Configuration is preserved where relevant.
- [ ] Approval status is recorded.
- [ ] Superseded outputs are marked.
- [ ] Reproduction steps exist where needed.

## Security

- [ ] Secret values are not stored in general documentation.
- [ ] Environment files are ignored or protected.
- [ ] Agents receive least-privilege access.
- [ ] Sensitive customer or personal data is restricted.
- [ ] Production and development access are separated.
- [ ] Audit reports redact sensitive values.

## Instruction files and memory

- [ ] One canonical instruction file; tool-specific files point to it.
- [ ] Instruction files stay within their size budget.
- [ ] Instruction-file lint passes (paths, imports, secrets, copies).
- [ ] Memory entries record date, source, and type.
- [ ] Memory consolidation is proposed as a diff and approved by the owner.
- [ ] Untrusted content cannot become memory.

## Audit process

- [ ] Audits are read-only by default.
- [ ] Findings include evidence.
- [ ] Confidence and severity are separated.
- [ ] Exact facts use deterministic checks.
- [ ] Proposed changes require approval.
- [ ] Structural changes have backups.
- [ ] Retrieval failures are backtracked to root cause.
- [ ] Previous audit findings are reviewed.

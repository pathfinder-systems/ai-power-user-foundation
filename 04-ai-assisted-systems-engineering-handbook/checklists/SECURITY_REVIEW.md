# Security Review Checklist

- [ ] authentication and authorization are explicit
- [ ] object-level access is controlled
- [ ] secrets and sensitive data are protected
- [ ] untrusted input and tool output are validated
- [ ] prompt-injection risk is considered
- [ ] agent access follows least privilege
- [ ] destructive actions require approval
- [ ] production access and audit trail are controlled
- [ ] no agent session combines private data, untrusted content, and external communication without a removed leg or an approval gate
- [ ] tool results, retrieved documents, and other agents' outputs are treated as untrusted
- [ ] third-party MCP servers, skills, plugins, and hooks are reviewed, pinned, and inventoried
- [ ] changes to instruction files, hooks, and permission settings get security review
- [ ] memory entries record their source, and untrusted content cannot become memory
- [ ] audit logs cannot be changed by the agent they record

See `AGENT_THREAT_MODEL.md` for the full threat model.

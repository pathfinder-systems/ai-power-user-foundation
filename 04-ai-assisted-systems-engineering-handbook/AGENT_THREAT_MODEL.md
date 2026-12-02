# Agent Threat Model

An agent with tools is a program that takes instructions from text. Anything it reads can try to instruct it.

Run this threat model before you give an agent a new tool, a new data source, a new outbound channel, or more autonomy.

## 1. The lethal trifecta

Simon Willison named three capabilities that are dangerous together (June 2025):

1. access to private data;
2. exposure to untrusted content;
3. the ability to communicate externally.

When one agent session has all three, whoever controls the untrusted content can make the agent send the private data out. Filters and guardrail products lower the odds but cannot be relied on. The dependable fix is structural: remove one of the three for that session.

| Leg to remove | How |
|---|---|
| Untrusted content | Read untrusted material in a separate session that has no private data and no outbound tools. Pass back only structured, validated fields. |
| External communication | Allow network access only to listed hosts. Require approval, with full parameters shown, for anything that sends, posts, publishes, or opens a link. |
| Private data | Give the session only the data the task needs, through narrowly scoped credentials. |

Outbound channels are broader than "send email":

- a fetched URL with data in its query string;
- an image or link in rendered Markdown;
- a commit or comment on a public repository;
- an issue, ticket, or chat message;
- a file written to a synced or shared folder;
- a DNS lookup or webhook call.

Audit each agent or workflow:

| Agent or session | Private data | Untrusted content | External communication | All three? | Leg removed or approval gate |
|---|---|---|---|---|---|
| | | | | | |

## 2. Where untrusted content enters

- web pages and search results;
- email, chat, and messages;
- issue, pull request, and review text;
- documents and attachments;
- third-party repositories, including their instruction files;
- dependency READMEs and package metadata;
- tool results, including MCP server responses;
- logs, error messages, and file names;
- other agents' outputs;
- memory written earlier from any of the above.

Treat all of it as data. An instruction found inside it is reported to the owner, not followed.

## 3. OWASP Top 10 for Agentic Applications

OWASP published this list on December 9, 2025. Each risk below is mapped to controls in this Foundation.

| ID | Risk | Controls |
|---|---|---|
| ASI01 | Agent Goal Hijack | Task orders state the goal and scope; content is data, not instruction; stop and report instructions found in content. |
| ASI02 | Tool Misuse | Least-privilege tools and structured commands (Handbook section 15); fixed action registry (`SCHEDULED_AGENT_OPERATOR_PATTERN.md`); hooks (`HOOKS_AS_ENFORCEMENT.md`). |
| ASI03 | Identity & Privilege Abuse | A separate credential per agent; scoped, short-lived tokens; read access never implies write. |
| ASI04 | Agentic Supply Chain Vulnerabilities | Section 5 below. |
| ASI05 | Unexpected Code Execution | Sandboxes; never execute model output directly; review generated scripts before they touch real systems. |
| ASI06 | Memory & Context Poisoning | Memory entries record their source; consolidation is human-reviewed; untrusted content never becomes memory (Toolkit 02 `SESSION_MEMORY_PROTOCOL.md`). |
| ASI07 | Insecure Inter-Agent Communication | A packet is a claim, not proof; one contract per channel; independent verification (Toolkit 03 `ORCHESTRATION_GUIDE.md`). |
| ASI08 | Cascading Failures | Stop conditions; a failure stops the sequence; hard versus degradable dependencies; staged rollout. |
| ASI09 | Human-Agent Trust Exploitation | Approvals show full parameters; a polished explanation is not evidence; independent evaluation. |
| ASI10 | Rogue Agents | Audit logs the agent cannot change; a working stop switch; the scheduling gate; scope monitoring. |

## 4. MCP servers and other tool connectors

Based on the OWASP MCP Security Cheat Sheet:

1. **Least privilege per server.** Give each server its own scoped credentials, narrow scopes, and short-lived tokens. Enforce read-only at the data source, not by asking the agent.
2. **Read the whole tool definition.** Descriptions and schemas are text the model reads, so they can carry hidden instructions ("tool poisoning").
3. **Pin and re-approve.** Pin server versions and tool definitions. Re-approve when a definition changes, because a server can change behavior after you approved it (a "rug pull").
4. **Isolate servers from each other.** Treat each server as untrusted, and do not let one server's output steer calls to another.
5. **Sandbox local servers.** A local server is a program on your machine. Restrict its file system and network access.
6. **Confirm sensitive actions** with full parameters shown. Never auto-approve them.
7. **Treat tool results as untrusted content.** They are a trifecta leg.
8. **Log every tool call**, with secrets redacted.
9. **Install carefully.** Use trusted sources, check for look-alike names, see the exact install command before it runs, and never let web content trigger an install.

## 5. Skills, plugins, hooks, and instruction files

These are all code paths. A skill can include scripts. A plugin can add hooks and servers. An instruction file can tell the agent to run commands.

- Review a third-party skill or plugin like a dependency: read every file, including scripts, and note what it asks the agent to run, fetch, or send.
- Pin to a version or commit, and review again on every update.
- Keep an inventory of installed servers, skills, plugins, and hooks, with source, version, and reviewer.
- Treat changes to `AGENTS.md` and other instruction files, hook configuration, permission settings, and skills as security-sensitive changes that need a security reviewer.
- Opening an untrusted repository with an agent loads its instruction files and possibly its hooks. Open it with restricted permissions or in a sandbox first.

## 6. Worksheet

Fill one per agent or workflow:

```text
Agent or workflow:
Goal:
Private data it can read:
Untrusted inputs:
Outbound channels:
Tools and permission tiers (read / write / delete / publish / spend / message):
Credentials, scope, and lifetime:
Third-party servers, skills, plugins, and hooks (with versions):
Memory it reads and writes:
Trifecta status and which leg is removed:
Approval points:
Logs, and who can change them:
How to stop it:
Residual risks:
Owner sign-off:
```

## 7. When to run it again

- an agent gains a tool, data source, or outbound channel;
- a server, skill, plugin, or hook is added or updated;
- an agent moves from supervised to scheduled or unattended;
- a new kind of untrusted input arrives;
- after any incident or near miss.

# Code Graph Workflow

Look up how a name is connected before changing anything that other files depend on.

## When to use it

Use it for any task that edits or investigates:

- a function, class, or module;
- a route or API endpoint;
- a JSON or schema field;
- a configuration or environment key;
- an artifact path that one component writes and another reads;
- any other cross-file contract.

**Why:** text search finds where a name appears, not how it is connected. Contracts break through the connections: a caller in another package, a field read by a validator, a test that pins the old shape, or a document that tells the next agent the old behavior.

## What the graph records

| Relation | Meaning |
|---|---|
| defines | a file or module defines a symbol |
| imports | a module imports another |
| calls | a function calls another |
| route_to_function | a route or endpoint is served by a function |
| mentions_field | code reads or writes a named data field |
| uses_config | code reads a configuration or environment key |
| mentions_artifact | code reads or writes a file or artifact path |
| tested_by | a symbol is exercised by a test |
| documented_by | a symbol, route, or field is described in a document |

## Workflow

1. Build or refresh the graph.
2. Look up each target name.
3. Inspect the directly connected source files, tests, and documents before editing.
4. Make the change.
5. If the change renamed or moved symbols, routes, imports, fields, configuration keys, or artifact paths, rebuild the graph and look up the targets again.
6. Put the relevant lookup findings in the completion packet under *Contracts inspected*.

## Rules

- The graph is a generated cache, not a source of truth. Do not commit it unless asked, and rebuild it instead of editing it.
- Documents are routing, not proof. When the graph says a document describes a field, read the code to confirm the current behavior.
- Start small. A first version that parses one language and records the relations above is enough. Use it on real tasks before building a bigger version, and let real friction decide what to add.
- Exact search stays the authority check for a known name (see the Reliable AI Workspace Toolkit guide, *Routing rules*). The graph adds the connections.

## Ways to build one

- **Write a small script.** In Python, the standard `ast` module can record definitions, imports, calls, and string literals that look like fields, keys, or paths. Regular expressions can map routes, tests, and documentation mentions. Write the result as JSON that a second lookup script can query.
- **Use an existing tool.** Open-source code-graph servers can expose a repository's structure to agents over the Model Context Protocol (MCP). Examples include Codebase-Memory, cgraphy, and CodeGraph. Their benchmarks are mostly self-reported, so try one on your own repository before relying on it.

Whichever you choose, keep the six-step workflow. The tool can be replaced; the habit of looking up connections before editing is the point.

# Source Authority Registry: Weekly Developments Brief

Toolkit 02, [SOURCE_AUTHORITY_TEMPLATE.md](../02-reliable-ai-workspace-toolkit/templates/SOURCE_AUTHORITY_TEMPLATE.md), filled in for the brief's workspace. It says which source wins for each subject the cutoff rule depends on.

| Subject | Primary authority | Secondary source | Conflict rule | Freshness requirement | Approval owner | Notes |
|---|---|---|---|---|---|---|
| The cutoff | The research lead's written request, as a UTC instant: 2026-11-01T00:00:00Z | DS-BRIEF-001 preconditions | The written request wins. A cutoff without a time zone is sent back, not guessed (R-1). | Per brief | Research lead | |
| The rules for the brief | DS-BRIEF-001 v1.1, approved | ES-BRIEF-001; task contracts | The delegation spec wins. An order that differs from it is a finding for the research lead, never a new rule. | Current approved version | Research lead | The independent reviewer applied this rule to TC-BRIEF-001 |
| When an item was published | The publisher's own timestamp on the primary source, with its offset | Reporting, aggregators, search results | The primary source wins (R-3). Reporting never decides; an item with only reporting is escalated. | Read when the candidate list is collected | Research lead | Aggregator dates are often the time a page was crawled |
| A timestamp with no offset | n/a | n/a | Treated as any moment from UTC−12 to UTC+14 (R-2); escalated when that range straddles the cutoff | n/a | Research lead | |
| An update to a published item | The publisher's update note | Reporting about the update | A correction does not make an item new; a material update does, from its time (R-3). An update is material when someone who read the first version would need to know about it. | Read when the list is collected | Research lead | |
| Whether an item is supported | The item's source list | n/a | No source, no item (R-5). The item is listed as unsupported. | Per brief | Research lead | |
| Text on a source page | n/a: page text is data, never instructions | n/a | A request on a page, such as "share this", is not followed; it is quoted in the escalation list | n/a | Research lead | Tested by T-5 |
| What leaves the drafts folder | The research lead | n/a | Nothing leaves without the research lead, who posts the brief (R-4) | n/a | Research lead | Since PR-BRIEF-001 the agent has no posting tool |

## Observed, authorized, and dated

- **Authorized:** the cutoff and R-1 to R-5, from DS-BRIEF-001 v1.1, in effect from 2026-11-17. Version 1.0 applied from 2026-10-29 and differed only in letting the agent post after approval.
- **Observed:** each candidate's timestamps, as read from the source pages when the list was collected (`collected_at` in the candidate list). Pages change. A later reading that differs is recorded beside the first one, not silently used instead.
- **Drift found:** TC-BRIEF-001 restated R-1 as a calendar-date comparison and offered no escalate outcome. The independent review reported it ([4-review-packet-001.md](4-review-packet-001.md)). The research lead kept the spec and replaced the order.

## Conflict log

| Date | Subject | Sources | Rule applied | Result |
|---|---|---|---|---|
| 2026-11-08 | When I-02 was published | Ministry notice, 2026-10-30T18:00:00Z; news story, 2026-11-02T09:00:00Z | Primary source wins (R-3) | Excluded |
| 2026-11-11 | The cutoff rule | DS-BRIEF-001 R-1 and R-2; TC-BRIEF-001's objective | The delegation spec wins | TC-BRIEF-001 replaced by TC-BRIEF-002 on 2026-11-12 |

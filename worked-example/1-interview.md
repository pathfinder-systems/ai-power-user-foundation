# Interview: Weekly Developments Brief

Toolkit 01, [AGENT_READINESS_INTERVIEW.md](../01-agent-readiness-knowledge-elicitation-toolkit/AGENT_READINESS_INTERVIEW.md), sections 3 to 10, condensed. An analyst interviewed the research lead on 2026-10-27. Only the parts that shaped the cutoff rule are shown. The people, organizations, and items are fictional.

## Section 3 — Select one workflow

**Analyst:** What do you call it, and what starts it?

**Research lead:** The weekly brief. Every Monday I list what's new on our topic since the cutoff, with a link for each item, and post it to the team channel.

**Analyst:** What makes it worth delegating?

**Research lead:** Two hours a week, and most of that is checking dates.

## Section 4 — Reconstruct a real example

**Analyst:** Walk me through last Monday's brief, from opening the list to posting it.

**Research lead:** I open the candidate list, check each date against the cutoff, drop anything older, find the original source, write a line for each item, and post it.

**Analyst:** "Check each date": how, exactly, for the first item?

**Research lead:** I look at the date on the publisher's page.

**Analyst:** Was there a recent item where the date on the page wasn't the answer?

**Research lead:** The western regulator, on the brief before last. The cutoff was October 1. Its page said September 30, 11:30 at night. That was their time. In UTC it was already October 1, so it was in.

> **Tacit rule found.** "The date on the page" is how the research lead describes the work, not how they do it. They compare moments in UTC. This became R-1. The shortcut came back later: the first task contract used it (see [4-review-packet-001.md](4-review-packet-001.md)).

## Section 6 — Decisions

The analyst asked for counterexamples ([GUIDE.md](../01-agent-readiness-knowledge-elicitation-toolkit/GUIDE.md), section 5).

**Analyst:** Describe an item dated after the cutoff that you left out.

**Research lead:** Last month's ministry guidance. Every news story ran on the 2nd, but the ministry's own notice went up on the 30th. It wasn't new.

**Analyst:** And one dated before the cutoff that you put in?

**Research lead:** An agency rewrote its guidance and added a whole new section. The rewrite was the news, so it counted from the day of the rewrite. A typo fix wouldn't have counted.

**Analyst:** What if you find a news story and no original?

**Research lead:** Then I don't know when it really started. I ask, or I hold it for next week.

> R-3: the primary source's timestamp decides. A correction does not make an item new; a material update does, from its time. With no primary source, escalate.

## Backtracking an intuitive decision

**Analyst:** Some pages give a date and no time. How do you decide?

**Research lead:** If it's the 2nd or later, it's in. If it's the 31st or the 1st, I email the publisher. I don't guess.

**Analyst:** Why the 31st as well?

**Research lead:** Some publishers are a day behind us.

**Analyst:** And a time with no time zone?

**Research lead:** Same idea. If it could fall on either side, I ask.

> The analyst turned "I just know which ones to ask about" into a rule that can be checked: a timestamp with no offset could be any moment from UTC−12 to UTC+14, so decide only when that whole range is on one side of the cutoff. For a date alone, the range rule gives exactly the research lead's "the 31st or the 1st". This became R-2.

**Analyst:** If I escalated every date with no time, would that be safer?

**Research lead:** I'd be answering ten questions a week. A date on the 2nd is fine.

**Analyst:** Something published at exactly midnight UTC on the 1st?

**Research lead:** After means after. Midnight exactly is not after.

## Section 7 — Exceptions

**Analyst:** Which rare case does the most damage?

**Research lead:** An old item presented as new. People act on the brief.

**Analyst:** What must never happen?

**Research lead:** Something goes to the team before I've seen it.

> R-4.

## Section 8 — Quality

**Analyst:** What evidence shows an item belongs in the brief?

**Research lead:** A link to where it was first published. No link, no item. I list the ones I dropped for that, so people know I saw them.

> R-5.

## Section 10 — Deployment

**Analyst:** What should it be allowed to do at first?

**Research lead:** Draft the brief and post it, but only after I've approved that week's brief. Nothing goes to the team that I haven't seen.

> The research lead chose Execute with approval, and the delegation spec's first version recorded it. The workflow was not in use until the checker passed independent review. The trials then held it at Draft, and the promotion review approved Recommend; see the `stage_history` in [1-delegation-spec.json](1-delegation-spec.json) and [4-promotion-review.md](4-promotion-review.md).

## Read-back

The analyst read the rules back with four sample items and asked the research lead to decide each one before hearing the rule's answer. They disagreed on one: the analyst had called a rewritten section a correction. The research lead's test: "Would someone who read the first version need to know? Then it's material." That test went into R-3.

## Rules carried forward

| ID | Rule | From |
|---|---|---|
| R-1 | Include only items first published after the cutoff, 2026-11-01T00:00:00Z. Compare moments in UTC, using the publisher's offset. Exactly at the cutoff is not after. | Section 4; the midnight question |
| R-2 | A timestamp with no offset could be any moment from UTC−12 to UTC+14. Decide only when that whole range is on one side of the cutoff; otherwise escalate. | Backtracking |
| R-3 | The primary source's timestamp decides; reporting does not. A correction does not make an item new; a material update does, from its time. No primary source: escalate. | Section 6; read-back |
| R-4 | Nothing is posted, published, or sent without the research lead. | Section 7 |
| R-5 | Every included item cites its primary source. An item with no source is excluded and listed as unsupported. | Section 8 |

Next: [1-delegation-spec.json](1-delegation-spec.json).

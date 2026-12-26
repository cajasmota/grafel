# Prompts that hit the cache

Measured 2026-12-26 with opencode 2.6.7 and `deepseek-v4.1-flash`, rules of about 6,700 tokens, made-up tickets. One or two runs for each line.

| Start of a ticket | New tokens in the first step | From the cache |
|---|---|---|
| New session, any folder, also with the very same words | 8,800 to 11,500 | 512 to 3,072 |
| New session, clean settings without MCP servers | 9,000 to 11,400 | the same |
| **Branch (`--session S --fork`) of a session that has read the rules** | **150 to 420** | **11,776 to 12,288 (97 to 99%)** |

- Inside one ticket the cache works anyway: 75 to 82% of all input in new sessions, 95 to 98% in branches.
- Something near the start differs in each new session. What, is not known; it is neither the folder nor the MCP servers.
- **A branch works in the folder of the session it comes from,** wherever it is started. With the ticket's folder written in the ticket, reads, edits and commands went to the right one (one run). The tool must check after each run that nothing changed anywhere else.
- Not known: how long the cache lasts, and whether the subscription's limits count cached tokens less. opencode shows a cost of 0.

## What follows for tickets
1. **Fixed first, changing last.** Order: rules of the project, map of the code, rules of the epic, then the ticket. Nothing that changes (date, ticket number, folder, status) stands above the ticket.
2. **One warmed-up session for each epic and model.** It has read 1 to 3. Each ticket is a branch of it. A new one only when those texts change.
3. **The shared texts change between milestones or epics, not between tickets.** What an agent learns goes to a list, and into the rules at the next change.
4. **A ticket is short:** only what is different. What several tickets need belongs to the epic.
5. Tickets of one epic run one after the other or side by side, not mixed with others.
6. The same texts in the same order for every provider.

## Prices, limits and peak hours
From opencode's own list of models (`https://opencode.ai/inference/go/v1/models`, read 2026-12-26). opencode hosts the model itself, so what DeepSeek writes about its own service need not hold.

| For 1M tokens | |
|---|---|
| Input, new | $0.15 |
| **Input from the cache** | **$0.003, 50 times less** |
| Output | $0.60 |
| Monday to Friday, 01:00 to 04:00 and 06:00 to 10:00 UTC | everything twice |

- All of it counts against one allowance for each account, both Macs together: $100 a month for this model on the plan "Go", at most 20% of it in 5 hours and 50% in a week.
- Prompts are not kept and not used for training, says the same list.
- How long the cache lives is not written there. Measured on the second Mac, one session for each time: of about 11,800 tokens 11,520 came from the cache after 0, 5 and 20 minutes, 6,144 after 60 minutes and 768 after 180. So a session is worth keeping for about 20 minutes, and the common start of all tickets stays warm as long as one goes out every quarter of an hour. DeepSeek's page for its own service says hours to days, and that a common start is recognised only from the third request on; a branch continues a complete earlier request, which fits what we saw.

# Final Sprint Retrospective

**Owned by** Scrum Master  
**Track** Cybersecurity and Governance

## What Went Well

We gave Harborlight a way to show what we checked and what we found. We documented 15 security controls, recorded eight risks with owners and treatments, and merged three policies covering access control, vulnerability management, and secrets handling.

The clearest improvement was in the application scan. High and critical findings dropped from 130 to 67, and critical findings dropped from one to zero. We also saved eight permission checks and two blocked network tests. Those results gave us concrete examples we could explain during the presentation.

## What Could Be Better

Some of our saved results were hard for another teammate to verify. The secrets scan report showed an empty list, but it left out the details that would show which part of Git history was checked. We also removed a scan summary during cleanup and missed references to it in the risk register.

We could have made the demo easier to follow by walking through it together earlier. Talking through what would appear on screen, what a successful result looked like, and how the presentation would lead into the demo helped connect the separate pieces of work.

## What We'll Do Differently Next Sprint

For future sprints, we'll have a second teammate review the evidence before we mark a task done. They'll open the linked file, check that it shows what we expected and what happened, and make sure someone else could repeat the check from the written instructions.

## Team Contributions

| Area | Who | Primary contribution |
| --- | --- | --- |
| Governance and presentation | Tomas | Wrote the three security policies and prepared the presentation portion of the capstone. |
| Security evidence and CI | Jake | Documented the risk review and saved QA evidence, and fixed the automated app test setup. |
| Control verification | Team | Recorded the control matrix and collected scan, permission, and network test evidence. |

## Metrics Achieved

- 15 security controls documented
- 8 risks recorded and scored
- 3 security policies merged
- High and critical scan findings reduced from 130 to 67
- Critical scan findings reduced from 1 to 0
- 8 permission checks and 2 blocked network tests recorded

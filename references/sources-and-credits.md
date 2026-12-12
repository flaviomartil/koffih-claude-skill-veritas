# Sources and credits

Veritas was composed after reading public legal-skill projects. What was taken, and what was left alone, by licence:

| Project | Licence | Use |
|---|---|---|
| anthropics/claude-for-legal | Apache 2.0 | Ideas adapted and rewritten: matter workspace, escalation matrix to name an approver, review playbooks with fallbacks, stakeholder summaries, contract and privacy review structure. No text copied verbatim |
| apiotrowski-afk/commercial-legal-pl | Apache 2.0 | Idea adapted: a jurisdiction-specific reference set beside a general method |
| evolsb/claude-legal-skill | MIT | Idea adapted: risk detection with market benchmarks per clause |
| zubair-trabzada/ai-legal-claude | No licence file | Read for orientation only; nothing copied |
| lawve-ai/awesome-legal-skills | CC BY-NC-ND 4.0 | Used as a map of what exists; nothing copied or derived (no derivatives, no commercial reuse) |
| gfodor/legal-skills | GPL 3 | Not used: copyleft would bind this repository. Patent work is out of Veritas scope |

The text of every statute is public. The corpus is rebuilt from the official sources by `corpus/fetch.py`; it is not
redistributed in this repository.

Adding a new source: check its licence first, record it here, and prefer rewriting an idea to copying a text.

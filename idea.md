Problem: Indie authors publishing on Amazon KDP have no simple way to track preorders for upcoming titles across multiple books. For example, Dylan Asdale is preparing a new AI guide and can see preorder counts in the KDP dashboard today, but there is no history, no export, and no royalty projection—so he has to log in daily, copy numbers into a spreadsheet by hand, and risks missing a preorder end date or miscalculating expected royalties.

Who: Self-published indie authors using Amazon KDP who have upcoming books with preorders enabled (e.g., Dylan Asdale of Asdale Dynamics, LLC, an Indiana-based AI author writing beginner-friendly AI manuals).

Today: They check the KDP dashboard manually, copy preorder counts into spreadsheets or rely on memory, and compute royalties by hand. This hurts because data isn't historical, there's no local export, manual entry is error-prone, and date/money math has no validation.

Alternatives: 1) Amazon KDP dashboard — shows current preorders but no history, no CSV export, requires manual daily checking, and needs an Amazon account online. 2) Generic spreadsheets — manual data entry only, no date or money validation, no CLI workflow, easy to forget updates.

Why this wins: A local-first Python CLI that stores preorders in JSON, exports CSV, tracks titles/dates/orders/royalties with tested date and money math, needs no API keys or network, and is purpose-built for KDP preorder tracking rather than a generic tracker.

VERDICT: BUILD

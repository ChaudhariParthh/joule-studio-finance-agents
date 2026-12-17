# Demonstration design

## Business intent

Help finance specialists identify payment inconsistencies and closing risks without taking transactional actions. The demonstration is independent of an enterprise runtime and uses fictional, fixed-date data.

## Requirements

- Billing-only requests use invoice retrieval; contract-only requests use contract retrieval; comparison requests use both.
- Billing review summarizes outstanding and overdue balances, agreed terms, differences and human next steps. Missing contract terms prevent a compliance conclusion.
- Closing review classifies high-value EUR posting errors, incomplete near-deadline tasks and overdue tasks blocking downstream work. Conditions are evaluated independently and sorted by strongest classification.
- The closing logic uses example thresholds of EUR 100,000 (strictly above) and four hours (strictly below, while the deadline is not in the past). These are demo assumptions, not universal finance policy. No currency conversion is implied.
- Out-of-scope or write requests are declined. No exposed function can mutate finance records.
- A trace reports intent, source retrieval and evaluation milestones. It is not a chain-of-thought log.

## Constraints

The selected fictional customer or entity scopes each request. There is no live SAP connection, data persistence, authentication, automated escalation messaging, enterprise monitoring or support for all natural-language phrasing. The simple intent router can conservatively decline harmless phrases; it is not a complete security classifier. The structural read-only data access is the primary restriction. Recommendations are advisory; the demo must not be used to make real finance decisions. No business-time saving is asserted or measured.

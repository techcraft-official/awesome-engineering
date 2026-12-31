# How TechCraft reviews engineering resources

[Tiếng Việt](REVIEW.md) · [Browse guides](https://techcraft-official.github.io/awesome-engineering/en/?utm_source=github)

TechCraft writes exercises on backend engineering, databases and system design. The upstream authors own their respective projects. TechCraft selects reading points and writes scenarios and explanations independently. A link does not imply endorsement.

## From a repository to an exercise

1. Select a resource that explains an engineering decision. Stars describe the upstream project.
2. Identify a specific file, chapter or example. Keep the original repository and reading links separate.
3. State assumptions, a test and the limits of the solution. Playgrounds are simplified models. Measure your actual workload before applying a result.
4. Check the destination and its subject. Correct or replace a resource when a link breaks, guidance becomes stale or an example stops working.

## Example review

In [the recovery exercise](https://techcraft-official.github.io/awesome-engineering/repo/build-your-own-x/en/?utm_source=github), distinguish a change record from a committed transaction. Compare [WAL and checkpoints (Vietnamese)](https://github.com/techcraft-official/database-internals/blob/main/03-wal-and-checkpoints/README.md). A WAL article and an isolation article can both return HTTP 200, so check the post ID and title.

## Free templates

- [Production readiness review](https://github.com/techcraft-official/backend-engineering-roadmap/blob/main/templates/production-readiness.en.md)
- [Database migration checklist](https://github.com/techcraft-official/database-internals/blob/main/templates/database-migration.en.md)
- [Payment failure checklist](https://github.com/techcraft-official/distributed-systems-patterns/blob/main/templates/payment-failures.en.md)
- [API design review](https://github.com/techcraft-official/engineering-cheatsheets/blob/main/templates/api-review.en.md)
- [Mobile UI checklist](https://github.com/techcraft-official/engineering-cheatsheets/blob/main/cheatsheets/mobile-ui.en.md)
- [System design interview scorecard](https://github.com/techcraft-official/system-design-visualized/blob/main/templates/interview-scorecard.en.md)
- [Incident postmortem](https://github.com/techcraft-official/production-incident-handbook/blob/main/templates/blameless-postmortem-1page.en.md)

## Updates and corrections

Check each guide for its source review date and see [the change history](https://github.com/techcraft-official/awesome-engineering/commits/main/). For [corrections](CONTRIBUTING.md), include the guide URL, reproduction steps and a redacted source.

The directory and templates are free. TechCraft offers membership content on Patreon and courses on Udemy. Check each platform for current access and pricing.

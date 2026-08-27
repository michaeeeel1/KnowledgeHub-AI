# Engineering Handbook

## Code Review

Every change should be submitted through a pull request. Before requesting review, the author should run automated tests locally and make sure the code follows the project's formatting and style rules.

Reviewers should focus on correctness, readability, maintainability, security, and possible edge cases. Small pull requests are preferred because they are easier to review and less likely to introduce regressions.

## Incident Response

When a production incident occurs, the first priority is to reduce user impact. Engineers should identify the affected service, check logs and metrics, and apply the safest available mitigation.

After the incident is resolved, the team should document the root cause, timeline, impact, and preventive actions. The purpose of the postmortem is to improve the system rather than assign blame.

## Deployment

Applications are packaged as containers and deployed only after automated tests succeed. Configuration and secrets should be provided through environment variables rather than stored directly in source code.

Production deployments should support rollback in case the new version introduces unexpected errors.

## Database Changes

Schema changes should be managed through migrations. Destructive database operations require additional review and should be designed to minimize downtime.

Indexes should be added when they improve important queries, but unnecessary indexes should be avoided because they increase storage usage and write cost.

## API Guidelines

REST endpoints should use appropriate HTTP methods and status codes. Input data must be validated before processing.

Clients may temporarily fail or exceed rate limits, so integrations should use timeouts, retries, and exponential backoff where appropriate.

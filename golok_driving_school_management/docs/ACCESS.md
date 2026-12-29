# Roles and workflow decisions

The school administrator implies manager, which implies reception. Instructors and school accountants are separate privileges. No school role grants native accounting privileges. Access is additive for deliberately combined roles. Global company restrictions intersect role permissions. The internal administrator receives the school admin group on installation.

| Role | Operational scope |
|---|---|
| Reception | Maintain learner contacts and enrollments, read packages and resources, schedule lessons |
| Manager | Reception plus course and resource configuration and certificate authority |
| Instructor | Own instructor record and assigned training work. No school billing permissions |
| School accountant | Read learner, course and enrollment for billing. Native Odoo invoice permissions still required |
| School administrator | Manager and school configuration. No implied system administration |

Use existing Odoo contacts or create from the partner selector with native contact permissions. Contact name, phone and email remain on the contact. Archive records for history. Company-specific sequences take precedence over shared fallback sequences. Registration is normalized globally by removing spaces and hyphens and capitalizing. The first admission date counts as day one. Confirmation freezes the agreement. Restart creates a fresh draft and retains the original cancellation.

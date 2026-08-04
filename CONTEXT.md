# Ubiquitous Language

## Course access

- **Course Grant**: The independent, source-specific fact that gives one user or one pending identity access to one course.
- **Pending Identity**: A verified-identity placeholder used when an imported learner has not yet registered. It can later be claimed by its matching identity.

## Batch activation

- **Grant Batch**: One operator-created activation request with one shared course set and one shared validity rule.
- **Batch Row**: One learner record parsed from a batch workbook. It carries validation and execution results but is not itself an entitlement.
- **Batch Grant**: The traceable association between a batch row, a selected course, and the course grant created for that row.
- **Preview**: Validation and result preparation before any course grant is created.
- **Execution**: The explicit operator action that creates the batch's course grants from validated rows.
- **Batch Revocation**: The super-administrator action that revokes only course grants created by one batch; it never revokes grants from other sources.
- **Identity Conflict**: A row whose verified phone and verified email belong to different users. It requires human resolution and creates no course grant.

## Manual operations grants

- **Manual Grant**: A super-administrator-created, source-specific course grant for exactly one phone or email identity and one or more published courses. It is permanent unless the operator sets one shared expiration date.
- **Existing Access Confirmation**: The explicit super-administrator acknowledgement required before a Manual Grant is added to a registered learner who already has effective website, free-claim, or batch access to a selected course.
- **Manual Grant Revocation**: The super-administrator action that revokes one exact administrator-source Course Grant with a required reason. It never revokes access from any other source.

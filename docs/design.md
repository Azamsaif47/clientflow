# ClientFlow interface

Style: Achromatic ledger, seed 1815635469. Geist is hosted locally. A cool, low-chroma ledger ground and narrow blue approval-progress marks carry the identity. The project list and approval queue are the signature composition. A labelled top navigation replaces the dealt icon rail: this app has three destinations and benefits from showing their names. No palette or type redraws.

The primary question is which deliverable needs a client decision. The owner sees projects, client names, deadlines, approved/total progress, and outstanding review counts. Client views show the same deliverables with decision forms. All totals are derived from SQLite. New accounts start empty. The four projects in seed_demo.py are fictional demonstrations, and none is presented as a real engagement.

Desktop uses a two-thirds project ledger and one-third decision queue on aligned outer edges. Phone stacks those regions and preserves all fields. Forms use visible labels; all actions are normal server-backed forms with CSRF protection. No charts invent activity, no third-party assets imply customer endorsement, and there is no email-send control.

## Review

Reviewed desktop, tablet, and mobile screenshots. The full record list intentionally extends below the shorter decision/preparation rail; stretching that rail would create empty panels. This is the accepted ragged-row warning. All inspector failure checks pass. Mobile controls were compacted into one filter row so the first record appears sooner. Counts and statuses come from the same persisted records and reflect real zero values. Forms, stage changes, approval decisions, and owner isolation are covered by integration tests. The demonstrated records are optional samples, not claimed customers or applications.

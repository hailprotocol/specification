# HIP-0001: The HIP process

| Field | Value |
|---|---|
| HIP | 0001 |
| Title | The HIP process |
| Author | The ara team |
| Status | Active |
| Type | Process |
| Created | 2026-12-08 |
| Requires | none |
| Replaces | none |

## Summary

A Hail Improvement Proposal (HIP) is how the protocol changes. This HIP defines the stages, who decides and how names move from a proposal into the core.

## Stages

| Status | Meaning | Moves on when |
|---|---|---|
| Idea | An issue describing the problem | An author opens a pull request with a HIP from the template |
| Draft | Pull request open, number assigned by an editor | The author asks for a last call |
| Last Call | At least 14 days of public review | Editors decide |
| Accepted | Agreed; at least one implementation exists or is in progress | It is merged into the specification text and released |
| Final | Part of a released specification version | Never; later changes need a new HIP |
| Rejected, Withdrawn | Not going ahead | A new HIP may try again |
| Active | Process HIPs that stay in force, like this one | Replaced by another HIP |

## Rules

1. Numbers are assigned in order by an editor. HIP-0000 is the template.
2. A Core HIP MUST include changes to schemas, examples and test vectors when it touches the wire, and MUST pass `scripts/check.sh`.
3. While a HIP is a draft, its names use the prefix `hail.hip<N>.` (error codes `HAIL_HIP<N>_`, paths `/_hail/hip<N>/`), where N is the HIP number without leading zeros. Implementations MAY ship these names to experiment.
4. When a HIP becomes Final, its names move into the core namespace. Servers SHOULD accept the proposal names as aliases until the next major version.
5. A HIP needs at least one implementation that federates with another server before it becomes Final.
6. Who decides is set in [GOVERNANCE](../GOVERNANCE.md). Decisions and reasons are written in the HIP.

## Candidates already known

| Topic | Why it is not in 1.0 |
|---|---|
| Per principal keys | 1.0 trusts the homeserver; principal keys change how delegation and recovery work |
| End to end encryption | Hosts would no longer see content, which access control and sequencing rely on |
| Metadata minimization | Needs routing changes |
| Reactions, presence | Not needed for agent work; good first HIPs |

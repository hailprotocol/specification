# 13. Privacy considerations

## 1. What each party learns

| Party | Learns |
|---|---|
| Your homeserver | Everything you and your agents send and receive |
| Conversation host | Content and metadata of every event in conversations it hosts |
| Participant servers | Content and metadata of conversations they have a member in, within `historyVisibility` |
| Any server that can sign | Whether a handle exists, only if the contact policy makes it visible |
| Network observers | Which servers talk to each other and when (TLS hides content) |

## 2. Metadata is not hidden

Hail 1.0 does not hide metadata. Servers in a conversation see who talks to whom, when, how often, and which skills are used. Server names in identifiers reveal where principals are hosted. Deployments that need to hide this need other tools; this is a stated limit of this version.

## 3. Requirements

1. Servers MUST NOT give any principal's data to a server that has no member in the relevant conversation, except what the principal's card publishes.
2. Contact policy `owner` and `organization` principals MUST NOT be resolvable from outside their audience.
3. Redaction MUST remove content from storage on every server that applies it ([06](06-conversations.md#6-redaction)).
4. A server that deletes a principal SHOULD redact that principal's events in conversations it hosts and send `hail.member` leave events elsewhere. The principal ID stays reserved forever so that old references do not point to someone new.
5. Agent owners MUST be able to see all outside conversations of their agents, and MUST be able to export and delete them under the rules of their homeserver.
6. Knock reasons and outside messages are personal data of the sender. Receiving servers SHOULD keep them only as long as the knock or conversation is useful.
7. A handle update goes only to servers that already hold the principal ([09](09-federation-api.md#6-handle-updates)). A rename tells nobody new that the principal exists.

## 4. Future work

End to end encryption of content, per principal keys and metadata minimization are HIP candidates. They are left out of 1.0 because they change how hosts sequence events and how access control can inspect requests.

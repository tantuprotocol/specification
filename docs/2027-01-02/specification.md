# File update scope

## File updates

An agent finishes an edit and another agent takes over. The files still match, but an approval may have expired, the evidence for a check may have changed, or the update may already have taken effect. Tantu describes a transport-independent proposal for a bounded file update. The receiver evaluates the proposal against observations it obtains independently. This document defines the input bytes, the binding to the proposed contents, an ordered decision procedure and the conditions for applying a change. A worked example includes the complete proposal and the exact input to its digest. A proposal grants no authority.

## Scope and roles

A producer proposes creation or replacement of a finite set of files in one work scope. A receiver checks the proposal. An applying host controls the operation that changes those files. One implementation may serve several roles. A handoff may cross agents, sessions or devices. No model or agent is required.

The parties agree separately on authentication, a work namespace, the meanings of aliases and evidence, the trusted sources of candidate bytes and the consistency boundary of the store. Tantu defines no login, credentials, key exchange, service discovery, assignment, delivery, automatic approval, deletion, payment, or transaction spanning independent stores. It cannot discover all dependencies or infer a person's intent.

The terms "must", "should" and "may" denote a requirement, a recommendation and an option, respectively, for the specified role in this version. A deployment can impose stricter conditions on whether it acts. It preserves the specified evaluator result when reporting a Tantu decision.

---
name: principle-earn-each-test
description: "Apply when changing a safeguard or deciding which tests to add, keep or commit."
user-invocable: false
---

# Earn Each Test

A test earns its place when it catches a mistake the rest of the suite would let through.

**Protect a promise.** Start with what someone relies on. A good test survives a rewrite that keeps that promise and fails when the promise breaks. If you can change the outcome without failing the test, the test protects something else.

**Know what the evidence can prove.** A simulation can show how we respond to an assumption. It cannot prove the assumption. Check that the simulation agrees with reality where it matters. When the answer depends on behavior the substitute leaves out, exercise that behavior directly under safe conditions. Say what remains uncertain.

**Preserve what still matters.** Every safeguard has a history. Before relaxing one, understand the harm it prevented. Test the newly allowed case alongside the closest case that must still be refused. Follow each to its observable outcome.

**Make the failure visible.** See the test fail for the intended reason without the fix and pass with it. Reuse an existing test when it catches the same mistake. Keep one regression test per bug and one test per distinct promise a feature makes.

A temporary probe can settle a question without earning a permanent place in the suite. Remove it before committing. When no new test earns its place, explain how you verified the behavior and where coverage ends.

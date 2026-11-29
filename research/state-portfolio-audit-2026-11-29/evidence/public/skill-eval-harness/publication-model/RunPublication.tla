-------------------------- MODULE RunPublication --------------------------
CONSTANT AtomicSelection
VARIABLES writer, published, seen

Init ==
  /\ writer = "staged"
  /\ published = "old"
  /\ seen = "unread"

Backup ==
  /\ ~AtomicSelection
  /\ writer = "staged"
  /\ writer' = "between"
  /\ published' = "missing"
  /\ UNCHANGED seen

Install ==
  /\ writer = IF AtomicSelection THEN "staged" ELSE "between"
  /\ writer' = "done"
  /\ published' = "new"
  /\ UNCHANGED seen

Read ==
  /\ seen' = published
  /\ UNCHANGED <<writer, published>>

Next == Backup \/ Install \/ Read
ReaderSeesCommitted == seen # "missing"
===========================================================================

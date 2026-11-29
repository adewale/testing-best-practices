---- MODULE NonEmpty ----
EXTENDS Naturals
CONSTANT CopiesInput
VARIABLES phase, inputLength, valueLength, result
vars == <<phase, inputLength, valueLength, result>>

Init ==
    /\ phase = "raw" /\ inputLength \in {0, 1}
    /\ valueLength = 0 /\ result = "unread"

\* The public constructor snapshots or borrows the input, then checks length.
Construct ==
    /\ phase = "raw"
    /\ phase' = IF inputLength = 0 THEN "rejected" ELSE "ready"
    /\ valueLength' = inputLength
    /\ UNCHANGED <<inputLength, result>>

\* A caller still owns its original list and can call clear() on it.
ClearSource ==
    /\ inputLength = 1 /\ inputLength' = 0
    /\ valueLength' = IF phase = "ready" /\ ~CopiesInput THEN 0 ELSE valueLength
    /\ UNCHANGED <<phase, result>>

\* Read the public first property. The input item when present is "one".
ReadFirst ==
    /\ phase = "ready" /\ result = "unread"
    /\ result' = IF valueLength = 0 THEN "index-error" ELSE "one"
    /\ UNCHANGED <<phase, inputLength, valueLength>>

Next == Construct \/ ClearSource \/ ReadFirst
Spec == Init /\ [][Next]_vars

TypeOK ==
    /\ phase \in {"raw", "ready", "rejected"}
    /\ inputLength \in 0..1 /\ valueLength \in 0..1
    /\ result \in {"unread", "one", "index-error"}
FirstIsTotal == result # "index-error"
====

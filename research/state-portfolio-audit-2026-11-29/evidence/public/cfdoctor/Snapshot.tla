------------------------------ MODULE Snapshot ------------------------------
CONSTANT Exclusive
VARIABLES phase, marker, disk, publishedBy, inventoried
vars == <<phase, marker, disk, publishedBy, inventoried>>
Jobs == {1, 2}

Init == /\ phase = [j \in Jobs |-> "new"]
        /\ marker = FALSE
        /\ disk = 0 /\ publishedBy = 0 /\ inventoried = 0

\* capture, lines 258-266. Each process observes the destination separately.
Check(j) ==
    /\ phase[j] = "new"
    /\ phase' = [phase EXCEPT ![j] = IF marker THEN "refused" ELSE "eligible"]
    /\ UNCHANGED <<marker, disk, publishedBy, inventoried>>

\* capture, lines 270-275. Exclusive=TRUE models creating the marker once.
Enter(j) ==
    /\ phase[j] = "eligible"
    /\ phase' = [phase EXCEPT ![j] = IF Exclusive /\ marker THEN "refused" ELSE "owned"]
    /\ marker' = TRUE
    /\ UNCHANGED <<disk, publishedBy, inventoried>>

\* run_command, lines 158-179. Each job has a distinct deployment response.
Record(j) ==
    /\ phase[j] = "owned"
    /\ phase' = [phase EXCEPT ![j] = "recorded"]
    /\ disk' = j
    /\ UNCHANGED <<marker, publishedBy, inventoried>>

\* finish_snapshot, lines 215-229. The file inventory observes current bytes.
Publish(j) ==
    /\ phase[j] = "recorded"
    /\ phase' = [phase EXCEPT ![j] = "done"]
    /\ publishedBy' = j
    /\ inventoried' = disk
    /\ UNCHANGED <<marker, disk>>

Terminal == /\ \A j \in Jobs : phase[j] \in {"refused", "done"}
            /\ UNCHANGED vars
Next == (\E j \in Jobs : Check(j) \/ Enter(j) \/ Record(j) \/ Publish(j)) \/ Terminal
AgreesAtPublication == inventoried = publishedBy
=============================================================================

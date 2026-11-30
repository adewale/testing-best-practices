-------------------------- MODULE SessionQueue --------------------------
CONSTANT BindQueueToSession
VARIABLES phase, session, pending, sentFrom, sentTo

Init ==
  /\ phase = "ready"
  /\ session = "A"
  /\ pending = "none"
  /\ sentFrom = "none"
  /\ sentTo = "none"

Drop ==
  /\ phase = "ready"
  /\ phase' = "offline"
  /\ UNCHANGED <<session, pending, sentFrom, sentTo>>

Edit ==
  /\ phase = "offline"
  /\ pending = "none"
  /\ pending' = session
  /\ UNCHANGED <<phase, session, sentFrom, sentTo>>

Retry ==
  /\ phase = "offline"
  /\ phase' = "awaiting"
  /\ UNCHANGED <<session, pending, sentFrom, sentTo>>

Switch ==
  /\ phase = "offline"
  /\ phase' = "awaiting"
  /\ session' = IF session = "A" THEN "B" ELSE "A"
  /\ pending' = IF BindQueueToSession THEN "none" ELSE pending
  /\ UNCHANGED <<sentFrom, sentTo>>

Snapshot ==
  /\ phase = "awaiting"
  /\ phase' = "ready"
  /\ pending' = "none"
  /\ sentFrom' = pending
  /\ sentTo' = IF pending = "none" THEN "none" ELSE session
  /\ UNCHANGED session

Next == Drop \/ Edit \/ Retry \/ Switch \/ Snapshot
SameSession == sentFrom = sentTo
==========================================================================

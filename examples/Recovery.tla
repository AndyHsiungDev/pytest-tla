----------------------- MODULE Recovery -----------------------
VARIABLES phase, accepted, approved, writes
Pending(p) == /\ phase = p
              /\ accepted = (p # "start")
              /\ approved = FALSE
              /\ writes = 0
Saved(p) == /\ phase = p
            /\ accepted = TRUE
            /\ approved = TRUE
            /\ writes = 1
PendingNext(p) == /\ phase' = p
              /\ accepted' = (p # "start")
              /\ approved' = FALSE
              /\ writes' = 0
SavedNext(p) == /\ phase' = p
            /\ accepted' = TRUE
            /\ approved' = TRUE
            /\ writes' = 1
Init == Pending("start")
Next == \/ /\ phase = "start"
           /\ PendingNext("accepted")
        \/ /\ phase = "accepted"
           /\ (PendingNext("rollback") \/ SavedNext("commit"))
        \/ /\ phase = "rollback"
           /\ SavedNext("callback")
        \/ /\ phase = "callback"
           /\ SavedNext("duplicate")
DecisionRecorded == approved => writes = 1
===============================================================

-------------------------- MODULE Approval --------------------------
VARIABLES status, decided

Init == /\ status = "pending"
        /\ decided = FALSE

Approve == /\ status = "pending"
           /\ status' = "approved"
           /\ decided' = TRUE

Next == Approve

DecisionRecorded == status = "approved" => decided
=====================================================================

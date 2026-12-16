---------------------- MODULE Withdrawals ----------------------
EXTENDS Integers
VARIABLES balance, a, b, event

Init == /\ balance = 10
        /\ a = "new" /\ b = "new"
        /\ event = "start"

ReadA == /\ a = "new" /\ a' = "pending"
         /\ event' = "ReadA"
         /\ UNCHANGED <<balance, b>>
ReadB == /\ b = "new" /\ b' = "pending"
         /\ event' = "ReadB"
         /\ UNCHANGED <<balance, a>>

Result == IF balance >= 7 THEN "paid" ELSE "refused"
Debit == balance' = IF balance >= 7 THEN balance - 7 ELSE balance
SettleA == /\ a = "pending" /\ a' = Result /\ Debit
           /\ event' = "SettleA" /\ UNCHANGED b
SettleB == /\ b = "pending" /\ b' = Result /\ Debit
           /\ event' = "SettleB" /\ UNCHANGED a

Next == ReadA \/ ReadB \/ SettleA \/ SettleB
Conserved == /\ balance >= 0
             /\ balance + (IF a = "paid" THEN 7 ELSE 0)
                        + (IF b = "paid" THEN 7 ELSE 0) = 10
===============================================================

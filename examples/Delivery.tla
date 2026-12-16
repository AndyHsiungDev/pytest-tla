------------------- MODULE Delivery -------------------
VARIABLES
\* @type: Bool;
callbackDone,
\* @type: Bool;
retryDone,
\* @type: Int;
writes
Init == /\ callbackDone = FALSE
        /\ retryDone = FALSE
        /\ writes = 0
Callback == /\ ~callbackDone
            /\ callbackDone' = TRUE
            /\ UNCHANGED retryDone
            /\ writes' = 1
Retry == /\ ~retryDone
         /\ retryDone' = TRUE
         /\ UNCHANGED callbackDone
         /\ writes' = 1
Next == Callback \/ Retry
NotDone == ~(callbackDone /\ retryDone)
View == [c |-> callbackDone, r |-> retryDone]
WriteOnce == writes \in {0, 1}
========================================================

# User decisions on approval requests (D42)

One file per decision, written by Claude Web on the user's explicit instruction and pushed from the
user's machine. A queue entry of kind `decision` tells the dispatcher to resume the job with it.
Each file states: the job, the approval request it answers (path and commit), the decision in the
user's words, the decision number to record (next free D-number on main at the time of writing), and
exactly what the agent must record and do next. Agents never edit this folder.

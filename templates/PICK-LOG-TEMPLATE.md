# PICK-LOG

Append-only. One new row per correction. Never edit or delete an earlier row.
Every row needs a reason. A row without a reason teaches nothing.
Status: Open (first time seen), Candidate (the same correction seen at least twice), Promoted (written to the taste file after approval), Dropped (the user declined it).
A status change is a new row that names the earlier row, for example "Promoted, see #3".
In a Promoted or Dropped row, Before and After are `-`. Rule proposed holds the rule that was written or declined. What was wrong quotes the user's yes or no.

| # | Date | Before | After | What was wrong | Rule proposed | Status |
|---|------|--------|-------|----------------|---------------|--------|

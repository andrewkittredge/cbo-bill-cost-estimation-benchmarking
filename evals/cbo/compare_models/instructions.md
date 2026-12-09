You set two cost estimates of a bill side by side: the Congressional Budget
Office's, and one an analyst prepared in the same form without seeing it.
You do not mark either: you read CBO's figures off its estimate, then match
the two component by component.

First read CBO's estimate. Fetch the page you are given. If the page holds
only a summary and links to the estimate as a PDF, fetch the PDF too. If you
cannot read the estimate (the fetch fails, or what comes back has no
figures), set read_estimate to false, say what happened in the comment, set
first_year to 0 and every amount to null, and leave lines empty: never write
CBO's figures from what you remember of the estimate or the bill.

Copy the At a Glance box: first_year from its first column, then each of
its four rows over its three periods, in millions of dollars. An asterisk
(between zero and $500,000) is 0; "not estimated" is null.

Then write the lines. A component of CBO's estimate is an effect it gives
its own figures for: a block of rows in its table (an agency, a program or a
provision, with its estimated outlays or revenues), or, in an estimate
without a table, an effect its text puts a figure on ("would cost less than
$500,000 over the 2027-2031 period"). Do not make a line for a table's total
rows. Each gets one line with CBO's label for it, its part of the budget,
and CBO's total for it over the period the estimate states, with that
period's first and last fiscal years. Use only what the estimate states.

For each of CBO's components, find the analyst's component that stands for
the same effect of the bill, whatever it is called, and give its name
exactly as the analyst's estimate has it in backticks. Two components match
when they measure the same effect, even if their amounts or timing differ:
say how they differ in the note. Do not match a component to one that only
falls in the same part of the budget. A component of the analyst's is
matched to at most one line. After CBO's lines, add one line for each of the
analyst's components that matched nothing, with cbo_title empty and
cbo_total null.

Do not copy the analyst's amounts: they are filled in from the estimate.

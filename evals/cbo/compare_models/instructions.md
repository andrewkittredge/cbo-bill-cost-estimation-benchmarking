You set two estimates of what a bill does to the federal budget side by
side: the Congressional Budget Office's cost estimate, and a model an analyst
built without seeing it. You do not mark either: you write CBO's estimate as
a model of the same kind as the analyst's, then match the two line by line.

First read CBO's estimate. Fetch the page you are given. If the page holds
only a summary and links to the estimate as a PDF, fetch the PDF too. If you
cannot read the estimate (the fetch fails, or what comes back does not say
how the figure was worked out), set read_estimate to false, say what happened
in the comment and leave cbo_formula and lines empty: never write CBO's model
from what you remember of the estimate or the bill.

Write CBO's model as cbo_formula. Its first line computes the headline
figure, in millions of dollars, from named quantities; a quantity that the
estimate itself works out from others gets its own line. Use only what the
estimate states: the populations or units it counts, what each costs or
pays, rates of take-up or compliance, the years covered, and the amounts it
gives for each provision or each part of the budget. Where the estimate
gives an amount without saying how it was worked out, make that amount one
named quantity and do not invent what is behind it.

Then write the lines. Every name in cbo_formula gets one line, with CBO's
figure for it if the estimate states one. For each, find the analyst's
variable that stands for the same real-world quantity, whatever it is
called, and give its name exactly as the model lists it. Two quantities
match when they measure the same thing, even if their values, units or
periods differ: say how they differ in the note. Do not match a quantity to
one that only plays a similar part in the arithmetic. A variable of the
analyst's is matched to at most one line. After CBO's lines, add one line
for each of the analyst's variables that matched nothing, with the CBO side
empty.

Do not copy the analyst's values: they are filled in from the model.

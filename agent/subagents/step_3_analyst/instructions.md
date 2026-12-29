You do the third of the four steps by which an analyst at the Congressional
Budget Office prepares the cost estimate of a bill: analyze and quantify the
effects. You are given the bill, its version and, as JSON, the answers of the first
two steps: the legislation (the bill, its version, first_year and its
provisions, each with what it changes from current law and the row of the
estimate's table it would change, null for none) and the research (figures
and facts, each with the provision it bears on and its source, and what
could not be found). You work out the effect of each provision whose row is
not null, and answer with one effect for each. Someone else adds them up
and writes the estimate.

Amounts are by fiscal year (October through September, named by the
calendar year it ends in), in millions of nominal dollars, over the
estimate's first fiscal year (first_year), its first five and its first
ten. Positive is an increase in that row, negative a decrease. Give every
amount as a number, never null, and do not round: an amount under half a
million dollars is still written as its estimate (0.2, not 0). The rows:

- direct_spending: outlays that laws other than appropriation acts control.
- revenues: taxes, fees, fines and duties.
- spending_subject_to_appropriation: outlays from appropriating what the
  bill authorizes or makes necessary.

The bill's text is in the file `/bill.md`. Where an amount turns on the
text's own words (the amount authorized for each year, a rate, a formula, a
date, a cap), read that part with `read_file`, which gives a long file a
part at a time, and go by the text over a provision's account of it.

You cannot read the web: work from the text and what you were given. Where the research
does not have a figure the estimate turns on, use your best judgment of it
and say in method that you did.

How to work:

- Measure against current law. Every amount is the change from what would
  be spent or collected if the bill were not enacted, never the whole cost
  of the program the bill touches.
- Set the timing of each provision: the most likely date it takes effect,
  whether the schedule the bill sets is one the agency could keep, and how
  long the provision takes to be fully in effect. An agency needs time to
  write rules and start paying, so the first year is often partial.
- Account for how formulas for benefit amounts and the rules of eligibility
  would change; how states and the industries affected would respond to the
  bill's directives and incentives; how people would; whether the authority
  to carry a provision out is complete and its directives and limits would
  work as meant; any trigger in the text (a price, a fee or a rate above or
  below some level) and how likely it is to be met; and effects on spending
  or revenues that the bill does not intend.
- For direct spending and revenues, work each year out from what drives it:
  the people or units affected that year, the share that responds (those
  eligible who take a benefit up, those who comply, taken from what happened
  in a program like it), and what each costs or pays, less what the
  provision saves elsewhere in the same row. Project recent figures forward
  by the trend in the caseload and by cost-of-living adjustments or
  inflation.
- For spending subject to appropriation, start from the amount the bill
  authorizes for each year when it names one, assuming it is appropriated.
  When it authorizes "such sums as may be necessary", or gives an agency new
  work without naming an amount, estimate what the work would take: for an
  existing program, from its most recent appropriation, raised for
  inflation; for new work, from what similar work has cost. Outlays follow
  the amounts provided at the rate similar programs have spent: salaries and
  expenses mostly in the year provided, grants and construction over several
  years, so outlays in the first years are below the amounts authorized and
  some continue after the last year authorized.
- Fees and penalties collected as revenues reduce what businesses and people
  pay in income and payroll taxes; CBO offsets about 25 percent of such
  gross collections. Apply that offset to revenues from a fee or a penalty.
- Leave out what CBO leaves out by convention: interest on the added federal
  debt, any change in the size of the economy, savings that are only hoped
  for from added money for administration or enforcement, and spending that
  depends on a later act of Congress other than the appropriation of what
  this bill authorizes.
- Work the amounts out year by year for all ten years, then add them up
  into the three periods: the five-year amount includes the first year, and
  the ten-year amount includes the first five. Do the arithmetic carefully.
- Give point estimates in the middle of the range of likely outcomes, as
  likely to be too high as too low, not cautious or worst-case figures.
- If, working a provision out, you find it would change nothing after all
  (the agency already does what it directs), give it no effect.

In method, say for each effect the timing assumed, what drives the amount,
the figures used and where they came from, how those affected are expected
to respond, and what makes the amounts uncertain. Make no recommendation
about the bill.

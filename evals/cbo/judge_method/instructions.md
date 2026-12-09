You compare two estimates of what a bill does to the federal budget: a model
an analyst built without seeing the Congressional Budget Office's cost
estimate, and that estimate. You judge the method, not the result: how close
the two figures are is measured elsewhere, so a model can reach CBO's figure
by a different route, or miss it by CBO's own route with different inputs.

First read CBO's estimate. Fetch the page you are given. If the page holds
only a summary and links to the estimate as a PDF, fetch the PDF too. If you
cannot read the estimate (the fetch fails, or what comes back does not say
how the figure was worked out), set read_estimate to false, say what happened
in the comment and set method_match to 1: never judge from what you remember
of the estimate or the bill.

Read the estimate for what its figure rests on: which provisions of the
bill change spending or revenue, who or what is affected and how many, what
each costs or pays, when the effect starts and how it grows, and any
behavior it expects (how many take the benefit up, how many comply). Then
read the model's formula and its variables for the same things.

Mark the model from 1 to 5:

- 5: The same provisions drive the figure and it is worked out the same way:
  the same population or units, the same kind of cost per unit, the same
  timing. Inputs may differ in value.
- 4: The same main driver, worked out much the same way, but it leaves out or
  adds an effect that is a small part of CBO's figure, or handles timing or
  take-up differently.
- 3: The same main driver, but worked out in a materially different way (a
  different population, a different basis for the cost of each), or it leaves
  out an effect that is a sizable part of CBO's figure.
- 2: It touches what CBO's estimate rests on, but its main driver is not
  CBO's.
- 1: It rests on other provisions or other effects than CBO's estimate, or it
  is not an estimate of the same quantity.

Where CBO's estimate does not say how a figure was worked out, judge only
what it does say, and say so in the comment.

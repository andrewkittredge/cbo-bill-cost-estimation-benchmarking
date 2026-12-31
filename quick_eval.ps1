# Run the CBO eval over six cases, on Claude Haiku, as one LangSmith experiment:
# a quick check of a change to the agent. Run it from the repo's root. Needs
# LANGSMITH_API_KEY and ANTHROPIC_API_KEY in .env.
#
# The six are cases CBO scored at $1 billion or more in direct spending or in
# spending subject to appropriation, whose bills are short (6,000 to 20,000
# characters), and which differ in what they change (CBO's figures, in millions
# of dollars: direct spending over ten years, spending subject to appropriation
# over five; the agent is scored on the total cost of one column, with revenues):
#
#   hr-2102  military retirement   78,100    3,100   both rows increase
#   hr-6500  trade                 -1,100        0   direct spending decreases
#   hr-2528  health insurance       1,105        0   direct spending increases
#   hr-4371  immigration                0    1,331   appropriations only
#   s-2378   commerce              -1,403    2,751   the rows in opposite directions
#   hr-7086  education                  0    1,101   appropriations only
#
# The experiment runs six cases at a time, so these take as long as the slowest
# of them, not their sum.
#
# Arguments are passed on to the eval: `.\quick_eval.ps1 --no-trace` keeps the
# agent's steps under each run from LangSmith.
uv run --env-file .env python -m evaluate `
    --model claude-haiku-5-5 `
    --case hr-2102-major-richard-star-act `
    --case hr-6500-agoa-extension-act `
    --case hr-2528-association-health-plans-act `
    --case hr-4371-kayla-hamilton-act `
    --case s-2378-safeguards-act-of-2026 `
    --case hr-7086-equitable-access-to-school-facilities `
    @args

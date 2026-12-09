# judge_method

Marks how close the agent's method is to CBO's, from 1 to 5. It judges the
route, not the result: an estimate can reach CBO's figures by a different
route, or miss them by CBO's own route with different inputs. The figures
themselves are compared by `compare_models`, the other judge.

## What it does

1. Claude is sent what the agent was asked, the agent's estimate as JSON,
   and the URL of CBO's estimate.
2. Claude fetches CBO's estimate. Its one tool is a web fetch allowed on
   cbo.gov only, with three fetches: the estimate's page, the PDF it links
   to, and one to spare. (cbo.gov is blocked for the agent, not for the
   judge.)
3. Claude answers with a `Verdict`: whether it could read the estimate, a
   comment of two to five sentences on where the two methods part, and the
   mark.

## The score

One score per run, `method_match`:

| Mark | Meaning |
|---|---|
| 5 | The same provisions drive the figures, worked out the same way. Inputs may differ in value. |
| 4 | The same main driver, worked out much the same way, with a small effect left out or added, or timing or take-up handled differently. |
| 3 | The same main driver, worked out in a materially different way, or a sizable effect left out. |
| 2 | It touches what CBO's estimate rests on, but its main driver is not CBO's. |
| 1 | It rests on other provisions or effects, or is not an estimate of the same effects. |

The score's comment is Claude's.

When Claude could not read CBO's estimate, there is no mark, only the
comment saying why: the method is never judged from memory. A run that
failed gets no score at all.

## Files

| File | What it holds |
|---|---|
| `judge_method.py` | `judge_method`, the evaluator LangSmith calls, and `FETCH_TOOL`, the cbo.gov-only fetch that `compare_models` uses too |
| `verdict.py` | `Verdict`, the form of Claude's answer |
| `instructions.md` | The judge's system prompt, with the scale above |
| `prompt.md` | The message that gives it one estimate and CBO's URL |

The judge may make 4 API requests (`REQUESTS`). Its tests are in
`tests/evals/cbo/judges/judge_method/`.

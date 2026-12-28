import re

BILL_NUMBER = re.compile(r"(H\.R\.|S\.) (\d+)")
"""A bill's number, as CBO's list gives it: 'H.R. 2102' or 'S. 410'."""

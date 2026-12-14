from build_dataset.read_cbo.estimate_section import estimate_section

HEAD = """\
---
title: H.R. 1, Sample Act | Congressional Budget Office
---
## Main menu

- [About CBO](https://www.cbo.gov/about/overview)

# H.R. 1, Sample Act

## On This Page

- **Estimate**
  * [At A Glance](#section0)
  * **Table**
    + [1. Estimated Budgetary Effects of H.R. 1](#section0-0)
- [Legislative Information](#legislative-info)

"""
ESTIMATE = """\
*H.R. 1, Sample Act*

| By Fiscal Year, Millions of Dollars | 2027 |
| --- | --- |
| Direct Spending (Outlays) | 8 |

## Bill Summary

H.R. 1 would do a thing."""
FOOT = """\
## Legislative Information

- [Available From Congress.gov](https://congress.gov/bill/119th-congress/house-bill/1)

## Footer Menu
"""


def test_the_estimate_is_what_lies_between_the_page_s_list_and_its_next_section():
    """The menus, the page's header and the sections after it are left out."""
    page = f"{HEAD}{ESTIMATE}\n\n{FOOT}"
    assert estimate_section(page) == ESTIMATE


def test_the_estimate_ends_at_the_data_where_the_page_has_it():
    """The data's section comes before the legislative information."""
    data = "## Data and Supplemental Information\n\n- [Table 1](https://www.cbo.gov/t.xlsx)\n\n"
    page = f"{HEAD}{ESTIMATE}\n\n{data}{FOOT}"
    assert estimate_section(page) == ESTIMATE


def test_there_is_no_estimate_in_a_page_laid_out_otherwise():
    """A page without the list or the section after it."""
    assert estimate_section("# H.R. 1, Sample Act\n\nA summary.") is None

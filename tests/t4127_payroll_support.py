"""Test support: CRA's payroll deductions formulas (T4127), annualized, for a salary only.

T4127 computes the tax to deduct from a pay period's pay. With one pay period a year (P = 1), a
salary and no claim other than the basic personal amounts, its formulas give the whole year's
federal tax (T1) and provincial or territorial tax (T2), and the CPP and EI contributions, from the
salary alone. Quebec is left out: T4127 has no Quebec provincial formulas and Quebec has its own
pension plan.

At one pay period a year, the formulas are those of an employee who gave no TD1 (the basic personal
amounts), plus, for the territories, the prescribed zone deduction of a full-year resident. The
figures are the year's full-year law, as T4127 prints them:
- 2025: the 121st edition (effective July 1, 2025): its Option 2 tables and formulas, which are not
  prorated for the mid-year changes, for the federal rate (14.5% for the year), Alberta and
  Manitoba, and its Table 8.1 for the others. The 120th edition (effective January 1, 2025) has
  15% federally for the whole year.
  https://www.canada.ca/content/dam/cra-arc/formspubs/pub/t4127-jul/t4127-jul-25e.pdf
- 2026: the 122nd edition (effective January 1, 2026), with the 123rd edition's Option 2 figures
  (effective July 1, 2026) for British Columbia, Newfoundland and Labrador and Prince Edward Island.
  https://www.canada.ca/content/dam/cra-arc/formspubs/pub/t4127-jan/t4127-01-26e.pdf
  https://www.canada.ca/content/dam/cra-arc/formspubs/pub/t4127-jul/t4127-jul-26e.pdf
- 2027: the 124th edition (effective January 1, 2027).
  https://www.canada.ca/en/revenue-agency/services/forms-publications/payroll/t4127-payroll-deductions-formulas/t4127-jan/t4127-jan-payroll-deductions-formulas-computer-programs.html
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")

# Provinces and territories T4127 covers a tax formula for, in the order of its Table 8.1.
JURISDICTIONS = ("AB", "BC", "MB", "NB", "NL", "NS", "NT", "NU", "ON", "PE", "SK", "YT")
NORTHERN = ("NT", "NU", "YT")
YEARS = (2025, 2026, 2027)


def _d(text: str) -> Decimal:
    return Decimal(text)


def _cents(amount: Decimal) -> Decimal:
    return amount.quantize(CENT, ROUND_HALF_UP)


@dataclass(frozen=True)
class Brackets:
    """One row of Table 8.1: the thresholds (A), the rates (R or V) and the constants (K or KP)."""

    thresholds: tuple[str, ...]
    rates: tuple[str, ...]
    constants: tuple[str, ...]

    def at(self, income: Decimal) -> tuple[Decimal, Decimal]:
        """The rate and constant of the highest bracket whose threshold is at most `income`."""
        row = max(i for i, t in enumerate(self.thresholds) if _d(t) <= income)
        return _d(self.rates[row]), _d(self.constants[row])

    @property
    def lowest_rate(self) -> Decimal:
        return _d(self.rates[0])


@dataclass(frozen=True)
class Figures:
    """What T4127 prints for one year."""

    # Table 8.3 to 8.7
    ympe: str
    yampe: str
    cpp_rate: str
    cpp_base_rate: str
    cpp_maximum: str
    cpp_base_maximum: str
    ei_rate: str
    ei_maximum: str
    # Table 8.2 and the basic personal amount formulas (BPAF, BPAMB)
    canada_employment_amount: str
    federal_personal_amount: str
    federal_personal_amount_floor: str
    federal_phase_out: tuple[str, str]
    federal_phase_out_reduction: tuple[str, str]
    personal_amounts: dict[str, str]
    # Step 1 to 5 of chapter 4: Alberta K5P, British Columbia S, Ontario V1 and S
    alberta_k5p_subtrahend: str
    british_columbia_reduction: tuple[str, str, str]
    ontario_reduction: str
    ontario_surtax_thresholds: tuple[str, str]
    tables: dict[str, Brackets]


def _table(thresholds: str, rates: str, constants: str) -> Brackets:
    return Brackets(tuple(thresholds.split()), tuple(rates.split()), tuple(constants.split()))


FIGURES: dict[int, Figures] = {
    2025: Figures(
        ympe="71300",
        yampe="81200",
        cpp_rate="0.0595",
        cpp_base_rate="0.0495",
        cpp_maximum="4034.10",
        cpp_base_maximum="3356.10",
        ei_rate="0.0164",
        ei_maximum="1077.48",
        canada_employment_amount="1471",
        federal_personal_amount="16129",
        federal_personal_amount_floor="14538",
        federal_phase_out=("177882", "253414"),
        federal_phase_out_reduction=("1591", "75532"),
        personal_amounts={
            "AB": "22323",
            "BC": "12932",
            "MB": "15780",
            "NB": "13396",
            "NL": "11067",
            "NS": "11744",
            "NT": "17842",
            "NU": "19274",
            "ON": "12747",
            "PE": "14650",
            "SK": "19491",
        },
        alberta_k5p_subtrahend="4800",
        british_columbia_reduction=("562", "25020", "40807"),
        ontario_reduction="294",
        ontario_surtax_thresholds=("5710", "7307"),
        tables={
            "CA": _table(
                "0 57375 114750 177882 253414",
                "0.1450 0.2050 0.2600 0.2900 0.3300",
                "0 3443 9754 15090 25227",
            ),
            "AB": _table(
                "0 60000 151234 181481 241974 362961",
                "0.0800 0.1000 0.1200 0.1300 0.1400 0.1500",
                "0 1200 4225 6039 8459 12089",
            ),
            "BC": _table(
                "0 49279 98560 113158 137407 186306 259829",
                "0.0506 0.0770 0.1050 0.1229 0.1470 0.1680 0.2050",
                "0 1301 4061 6086 9398 13310 22924",
            ),
            "MB": _table("0 47000 100000", "0.1080 0.1275 0.1740", "0 917 5567"),
            "NB": _table(
                "0 51306 102614 190060",
                "0.0940 0.1400 0.1600 0.1950",
                "0 2360 4412 11064",
            ),
            "NL": _table(
                "0 44192 88382 157792 220910 282214 564429 1128858",
                "0.0870 0.1450 0.1580 0.1780 0.1980 0.2080 0.2130 0.2180",
                "0 2563 3712 6868 11286 14108 16930 22575",
            ),
            "NS": _table(
                "0 30507 61015 95883 154650",
                "0.0879 0.1495 0.1667 0.1750 0.2100",
                "0 1879 2929 3725 9137",
            ),
            "NT": _table(
                "0 51964 103930 168967",
                "0.0590 0.0860 0.1220 0.1405",
                "0 1403 5145 8270",
            ),
            "NU": _table(
                "0 54707 109413 177881",
                "0.0400 0.0700 0.0900 0.1150",
                "0 1641 3829 8276",
            ),
            "ON": _table(
                "0 52886 105775 150000 220000",
                "0.0505 0.0915 0.1116 0.1216 0.1316",
                "0 2168 4294 5794 7994",
            ),
            "PE": _table(
                "0 33328 64656 105000 140000",
                "0.0950 0.1347 0.1660 0.1762 0.1900",
                "0 1323 3347 4418 6350",
            ),
            "SK": _table("0 53463 152750", "0.1050 0.1250 0.1450", "0 1069 4124"),
            "YT": _table(
                "0 57375 114750 177882 500000",
                "0.0640 0.0900 0.1090 0.1280 0.1500",
                "0 1492 3672 7052 18052",
            ),
        },
    ),
    2026: Figures(
        ympe="74600",
        yampe="85000",
        cpp_rate="0.0595",
        cpp_base_rate="0.0495",
        cpp_maximum="4230.45",
        cpp_base_maximum="3519.45",
        ei_rate="0.0163",
        ei_maximum="1123.07",
        canada_employment_amount="1501",
        federal_personal_amount="16452",
        federal_personal_amount_floor="14829",
        federal_phase_out=("181440", "258482"),
        federal_phase_out_reduction=("1623", "77042"),
        personal_amounts={
            "AB": "22769",
            "BC": "13216",
            "MB": "15780",
            "NB": "13664",
            "NL": "13094",
            "NS": "11932",
            "NT": "18198",
            "NU": "19659",
            "ON": "12989",
            "PE": "15000",
            "SK": "20381",
        },
        alberta_k5p_subtrahend="4896",
        british_columbia_reduction=("690", "25570", "44952"),
        ontario_reduction="300",
        ontario_surtax_thresholds=("5818", "7446"),
        tables={
            "CA": _table(
                "0 58523 117045 181440 258482",
                "0.1400 0.2050 0.2600 0.2900 0.3300",
                "0 3804 10241 15685 26024",
            ),
            "AB": _table(
                "0 61200 154259 185111 246813 370220",
                "0.0800 0.1000 0.1200 0.1300 0.1400 0.1500",
                "0 1224 4309 6160 8628 12331",
            ),
            "BC": _table(
                "0 50363 100728 115648 140430 190405 265545",
                "0.0560 0.0770 0.1050 0.1229 0.1470 0.1680 0.2050",
                "0 1058 3878 5948 9332 13331 23156",
            ),
            "MB": _table("0 47000 100000", "0.1080 0.1275 0.1740", "0 917 5567"),
            "NB": _table(
                "0 52333 104666 193861",
                "0.0940 0.1400 0.1600 0.1950",
                "0 2407 4501 11286",
            ),
            "NL": _table(
                "0 44678 89354 159528 223340 285319 570638 1141275",
                "0.0870 0.1450 0.1580 0.1780 0.1980 0.2080 0.2130 0.2180",
                "0 2591 3753 6943 11410 14263 17117 22823",
            ),
            "NS": _table(
                "0 30995 61991 97417 157124",
                "0.0879 0.1495 0.1667 0.1750 0.2100",
                "0 1909 2976 3784 9283",
            ),
            "NT": _table(
                "0 53003 106009 172346",
                "0.0590 0.0860 0.1220 0.1405",
                "0 1431 5247 8436",
            ),
            "NU": _table(
                "0 55801 111602 181439",
                "0.0400 0.0700 0.0900 0.1150",
                "0 1674 3906 8442",
            ),
            "ON": _table(
                "0 53891 107785 150000 220000",
                "0.0505 0.0915 0.1116 0.1216 0.1316",
                "0 2210 4376 5876 8076",
            ),
            "PE": _table(
                "0 33928 65820 106890 142520 200000",
                "0.0950 0.1347 0.1660 0.1762 0.1900 0.2000",
                "0 1347 3407 4497 6464 8464",
            ),
            "SK": _table("0 54532 155805", "0.1050 0.1250 0.1450", "0 1091 4207"),
            "YT": _table(
                "0 58523 117045 181440 500000",
                "0.0640 0.0900 0.1090 0.1280 0.1500",
                "0 1522 3745 7193 18193",
            ),
        },
    ),
    2027: Figures(
        ympe="76700",
        yampe="87400",
        cpp_rate="0.0575",
        cpp_base_rate="0.0475",
        cpp_maximum="4209.00",
        cpp_base_maximum="3477.00",
        ei_rate="0.0164",
        ei_maximum="1161.12",
        canada_employment_amount="1540",
        federal_personal_amount="16879",
        federal_personal_amount_floor="15214",
        federal_phase_out=("186157", "265203"),
        federal_phase_out_reduction=("1665", "79046"),
        personal_amounts={
            "AB": "23225",
            "BC": "13216",
            "MB": "15780",
            "NB": "14019",
            "NL": "15495",
            "NS": "12350",
            "NT": "18672",
            "NU": "20170",
            "ON": "13261",
            "PE": "15000",
            "SK": "21411",
        },
        alberta_k5p_subtrahend="4993.92",
        british_columbia_reduction=("690", "25570", "44952"),
        ontario_reduction="306",
        ontario_surtax_thresholds=("5940", "7603"),
        tables={
            "CA": _table(
                "0 60044 120088 186157 265203",
                "0.1400 0.2050 0.2600 0.2900 0.3300",
                "0 3903 10508 16092 26701",
            ),
            "AB": _table(
                "0 62424 157344 188813 251750 377625",
                "0.0800 0.1000 0.1200 0.1300 0.1400 0.1500",
                "0 1248 4395 6283 8801 12577",
            ),
            "BC": _table(
                "0 50363 100728 115648 140430 190405 265545",
                "0.0560 0.0770 0.1050 0.1229 0.1470 0.1680 0.2050",
                "0 1058 3878 5948 9332 13331 23156",
            ),
            "MB": _table("0 47000 100000", "0.1080 0.1275 0.1740", "0 917 5567"),
            "NB": _table(
                "0 53693 107388 198902",
                "0.0940 0.1400 0.1600 0.1950",
                "0 2470 4618 11579",
            ),
            "NL": _table(
                "0 46152 92303 164792 230710 294734 589469 1178938",
                "0.0870 0.1450 0.1580 0.1780 0.1980 0.2080 0.2130 0.2180",
                "0 2677 3877 7173 11787 14734 17681 23576",
            ),
            "NS": _table(
                "0 32080 64160 100827 162624",
                "0.0879 0.1495 0.1667 0.1750 0.2100",
                "0 1976 3080 3917 9608",
            ),
            "NT": _table(
                "0 54381 108765 176827",
                "0.0590 0.0860 0.1220 0.1405",
                "0 1468 5384 8655",
            ),
            "NU": _table(
                "0 57252 114503 186156",
                "0.0400 0.0700 0.0900 0.1150",
                "0 1718 4008 8662",
            ),
            "ON": _table(
                "0 55023 110049 150000 220000",
                "0.0505 0.0915 0.1116 0.1216 0.1316",
                "0 2256 4468 5968 8168",
            ),
            "PE": _table(
                "0 33928 65820 106890 142520 200000",
                "0.0950 0.1347 0.1660 0.1762 0.1900 0.2000",
                "0 1347 3407 4497 6464 8464",
            ),
            "SK": _table("0 55950 159856", "0.1050 0.1250 0.1450", "0 1119 4316"),
            "YT": _table(
                "0 60044 120088 186157 500000",
                "0.0640 0.0900 0.1090 0.1280 0.1500",
                "0 1561 3843 7380 18380",
            ),
        },
    ),
}

# The prescribed zone deduction (HD). T4127 takes it only as the amount the employee claims on the
# TD1, so these tests assume the claim of an employee who lived in a prescribed northern zone all
# year, alone in their own dwelling: $11 a day for the zone and $11 a day for the housing, for
# every day of the year, at most 20% of net income (Form T2222).
NORTHERN_RESIDENTS_DEDUCTION_PER_DAY = Decimal("22")
NORTHERN_RESIDENTS_DAYS = Decimal("365")
NORTHERN_RESIDENTS_SHARE_OF_NET_INCOME = Decimal("0.20")


@dataclass(frozen=True)
class PayrollDeductions:
    """One year's deductions from a salary by T4127's formulas, at one pay period a year."""

    cpp: Decimal
    cpp2: Decimal
    ei: Decimal
    federal_tax: Decimal
    provincial_tax: Decimal

    @property
    def income_tax(self) -> Decimal:
        return self.federal_tax + self.provincial_tax


def _personal_amount(figures: Figures, province: str, net_income: Decimal) -> Decimal:
    """TC for the federal amount (BPAF) and TCP otherwise: the basic personal amount as it applies
    to an employee who gave no TD1; Manitoba's (BPAMB) and Yukon's (BPAYT) are formulas of net
    income, Yukon's the federal one."""
    if province == "CA" or province == "YT":
        start, end = (_d(t) for t in figures.federal_phase_out)
        maximum = _d(figures.federal_personal_amount)
        if net_income <= start:
            return maximum
        if net_income >= end:
            return _d(figures.federal_personal_amount_floor)
        numerator, denominator = (_d(t) for t in figures.federal_phase_out_reduction)
        return _cents(maximum - (net_income - start) * numerator / denominator)
    if province == "MB":
        # 2025 prints the phase-out with 15,969 (January edition) and 15,591 (July edition); the
        # year's 15,780 is their average, and the July edition's Option 2 prints it as TCP.
        maximum = _d(figures.personal_amounts["MB"])
        if net_income <= 200000:
            return maximum
        if net_income >= 400000:
            return Decimal(0)
        return _cents(maximum - (net_income - 200000) * maximum / 200000)
    return _d(figures.personal_amounts[province])


def _ontario_health_premium(annual_income: Decimal) -> Decimal:
    """V2, the Ontario health premium."""
    a = annual_income
    if a <= 20000:
        return Decimal(0)
    if a <= 36000:
        return min(Decimal(300), Decimal("0.06") * (a - 20000))
    if a <= 48000:
        return min(Decimal(450), 300 + Decimal("0.06") * (a - 36000))
    if a <= 72000:
        return min(Decimal(600), 450 + Decimal("0.25") * (a - 48000))
    if a <= 200000:
        return min(Decimal(750), 600 + Decimal("0.25") * (a - 72000))
    return min(Decimal(900), 750 + Decimal("0.25") * (a - 200000))


def _contributions(f: Figures, salary: Decimal) -> tuple[Decimal, Decimal, Decimal]:
    """Chapter 6 (C and C2, rounded to the cent) and chapter 7 (EI) for `salary`."""
    cpp = max(
        Decimal(0),
        min(_d(f.cpp_maximum), _cents(_d(f.cpp_rate) * (min(salary, _d(f.ympe)) - 3500))),
    )
    cpp2 = max(
        Decimal(0),
        min(
            _cents(Decimal("0.04") * (_d(f.yampe) - _d(f.ympe))),
            _cents(Decimal("0.04") * (min(salary, _d(f.yampe)) - _d(f.ympe))),
        ),
    )
    ei_rate = _d(f.ei_rate)
    ei = min(_d(f.ei_maximum), _cents(ei_rate * min(salary, _d(f.ei_maximum) / ei_rate)))
    return cpp, cpp2, ei


def _incomes(
    f: Figures, province: str, salary: Decimal, cpp: Decimal, cpp2: Decimal
) -> tuple[Decimal, Decimal]:
    """Net income and annual taxable income A. Step 1: A = I - F5A - HD, F5 the enhanced part of
    the CPP and all of the second additional CPP; NI = A + HD."""
    enhanced_cpp = cpp * (_d(f.cpp_rate) - _d(f.cpp_base_rate)) / _d(f.cpp_rate) + cpp2
    net_income = salary - enhanced_cpp
    hd = Decimal(0)
    if province in NORTHERN:
        hd = min(
            NORTHERN_RESIDENTS_DEDUCTION_PER_DAY * NORTHERN_RESIDENTS_DAYS,
            NORTHERN_RESIDENTS_SHARE_OF_NET_INCOME * net_income,
        )
    return net_income, net_income - hd


def annual_payroll_deductions(year: int, province: str, salary: Decimal) -> PayrollDeductions:
    """Chapters 4, 6 and 7 of T4127 for `salary` paid once a year in `province` (T1 plus T2)."""
    f = FIGURES[year]
    cpp, cpp2, ei = _contributions(f, salary)
    net_income, a = _incomes(f, province, salary, cpp, cpp2)
    # The Canada employment amount uses the gross salary.
    base_cpp = min(cpp * _d(f.cpp_base_rate) / _d(f.cpp_rate), _d(f.cpp_base_maximum))
    cea = min(salary, _d(f.canada_employment_amount))

    # Steps 2 and 3: T3 and T1, with K1 = lowest rate x TC, K2 the CPP and EI credits, K4 the
    # Canada employment credit.
    federal = f.tables["CA"]
    rate, constant = federal.at(a)
    lowest = federal.lowest_rate
    k1 = lowest * _personal_amount(f, "CA", net_income)
    k2 = lowest * (base_cpp + ei)
    k4 = lowest * cea
    t1 = max(Decimal(0), rate * a - constant - k1 - k2 - k4)

    # Steps 4 and 5: T4 and T2 = T4 + V1 + V2 - S.
    table = f.tables[province]
    rate, constant = table.at(a)
    lowest = table.lowest_rate
    k1p = lowest * _personal_amount(f, province, net_income)
    k2p = lowest * (base_cpp + ei)
    k4p = lowest * cea if province == "YT" else Decimal(0)
    k5p = Decimal(0)
    if province == "AB":
        k5p = max(Decimal(0), (k1p + k2p - _d(f.alberta_k5p_subtrahend)) * Decimal("0.25"))
    t4 = max(Decimal(0), rate * a - constant - k1p - k2p - k4p - k5p)
    v1 = v2 = s = Decimal(0)
    if province == "BC":
        maximum, low, high = (_d(x) for x in f.british_columbia_reduction)
        if a <= low:
            s = min(t4, maximum)
        elif a <= high:
            s = min(t4, maximum - (a - low) * Decimal("0.0356"))
    if province == "ON":
        first, second = (_d(x) for x in f.ontario_surtax_thresholds)
        v1 = Decimal("0.20") * max(Decimal(0), t4 - first) + Decimal("0.36") * max(
            Decimal(0), t4 - second
        )
        v2 = _ontario_health_premium(a)
        s = max(Decimal(0), min(t4 + v1, 2 * _d(f.ontario_reduction) - (t4 + v1)))
    t2 = max(Decimal(0), t4 + v1 + v2 - s)
    return PayrollDeductions(cpp=cpp, cpp2=cpp2, ei=ei, federal_tax=t1, provincial_tax=t2)


def _salary_reaching(year: int, province: str, target: Decimal, *, net: bool) -> Decimal:
    """The salary, to the dollar, at which net income (`net`) or annual taxable income A reaches
    `target`: both only grow with the salary."""
    f = FIGURES[year]
    low, high = Decimal(0), Decimal(5_000_000)
    while high - low > 1:
        middle = ((low + high) / 2).to_integral_value()
        cpp, cpp2, _ = _contributions(f, middle)
        reached = _incomes(f, province, middle, cpp, cpp2)[0 if net else 1]
        if reached < target:
            low = middle
        else:
            high = middle
    return high


def salaries_to_check(year: int, province: str) -> tuple[Decimal, ...]:
    """Salaries that cover `province` in `year`: every $2,500 up to $150,000, every $20,000 up to
    $300,000 and a few above, then, one dollar below, at and above, each edge of T4127's formulas:
    the CPP, CPP2 and EI ceilings; the salary that reaches each federal and provincial bracket
    threshold, the Ontario health premium steps and the British Columbia reduction thresholds (all
    on annual taxable income A); and the salary that reaches the net income at which the federal
    and Manitoba basic personal amounts phase out."""
    f = FIGURES[year]
    salary_edges = {Decimal(3500), _d(f.ympe), _d(f.yampe), _d(f.ei_maximum) / _d(f.ei_rate)}
    taxable_edges = {
        _d(t) for t in (*f.tables["CA"].thresholds[1:], *f.tables[province].thresholds[1:])
    }
    net_edges = {_d(t) for t in f.federal_phase_out}
    if province == "MB":
        net_edges.update((Decimal(200_000), Decimal(400_000)))
    if province == "ON":
        taxable_edges.update(Decimal(t) for t in (20_000, 36_000, 48_000, 72_000, 200_000))
    if province == "BC":
        taxable_edges.update(_d(t) for t in f.british_columbia_reduction[1:])
    edges = {e.to_integral_value(ROUND_HALF_UP) for e in salary_edges}
    edges.update(_salary_reaching(year, province, t, net=False) for t in taxable_edges)
    edges.update(_salary_reaching(year, province, t, net=True) for t in net_edges)
    grid = {Decimal(s) for s in range(2_500, 150_001, 2_500)}
    grid.update(Decimal(s) for s in range(160_000, 300_001, 20_000))
    grid.update(Decimal(s) for s in (400_000, 500_000, 750_000, 1_000_000))
    for edge in edges:
        grid.update(edge + step for step in (-1, 0, 1))
    return tuple(sorted(s for s in grid if s > 0))

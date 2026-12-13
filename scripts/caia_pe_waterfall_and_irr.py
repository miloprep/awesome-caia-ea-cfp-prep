#!/usr/bin/env python3
"""
CAIA Alternative Investments Quantitative Reference:
1. Private Equity Multiples (DPI, RVPI, TVPI) & Whole-Fund (European) Waterfall
2. Hedge Fund Management + High-Water Mark Incentive Fee Calculation

Zero external dependencies (Python 3 standard library only).
Reference guide: https://www.miloprep.com/caia
"""


def run_pe_waterfall() -> None:
    print("=== CAIA: PRIVATE EQUITY MULTIPLES & EUROPEAN WATERFALL ===")
    committed_capital = 100_000_000.0
    paid_in_capital = 100_000_000.0
    distributed = 145_000_000.0
    residual_nav = 35_000_000.0

    dpi = distributed / paid_in_capital
    rvpi = residual_nav / paid_in_capital
    tvpi = dpi + rvpi
    print(f"DPI (Distributed / Paid-In):  {dpi:.2f}x")
    print(f"RVPI (Residual / Paid-In):    {rvpi:.2f}x")
    print(f"TVPI (Total Value / Paid-In): {tvpi:.2f}x")

    # Whole-Fund (European) Waterfall on a 5-year realized fund returning $180M total proceeds
    total_proceeds = 180_000_000.0
    hurdle_rate = 0.08
    years = 5
    carry_rate = 0.20  # 80/20 LP/GP split

    # Tier 1: Return of Paid-In Capital to LPs
    tier1_lp = min(total_proceeds, committed_capital)
    rem = total_proceeds - tier1_lp

    # Tier 2: Compounded 8% Preferred Return to LPs
    pref_target = committed_capital * ((1.0 + hurdle_rate) ** years - 1.0)
    tier2_lp = min(rem, pref_target)
    rem -= tier2_lp

    # Tier 3: 100% GP Catch-Up until GP holds 20% of cumulative profits (tier2_lp + tier3_gp)
    catchup_target = tier2_lp * (carry_rate / (1.0 - carry_rate))
    tier3_gp = min(rem, catchup_target)
    rem -= tier3_gp

    # Tier 4: 80/20 Residual Split
    tier4_lp = rem * (1.0 - carry_rate)
    tier4_gp = rem * carry_rate

    total_lp = tier1_lp + tier2_lp + tier4_lp
    total_gp = tier3_gp + tier4_gp
    total_profit = total_proceeds - committed_capital
    assert abs((total_lp + total_gp) - total_proceeds) < 1e-6
    assert abs(total_gp - carry_rate * total_profit) < 1e-6

    print(f"\nTotal Proceeds:               ${total_proceeds:,.2f} (Profit: ${total_profit:,.2f})")
    print(f"Tier 1 (LP Return of Cap):    ${tier1_lp:,.2f}")
    print(f"Tier 2 (LP 8% Comp Hurdle):   ${tier2_lp:,.2f}")
    print(f"Tier 3 (100% GP Catch-Up):    ${tier3_gp:,.2f}")
    print(f"Tier 4 (80/20 Residual):      LP ${tier4_lp:,.2f} | GP ${tier4_gp:,.2f}")
    print(f"FINAL SPLIT:                  LP ${total_lp:,.2f} | GP ${total_gp:,.2f} ({total_gp / total_profit * 100:.1f}% of profit)")


def run_hedge_fund_hwm() -> None:
    print("\n=== CAIA: HEDGE FUND HIGH-WATER MARK (2-and-20, Net of Mgmt Fee) ===")
    nav = 100.0
    hwm = 100.0
    mgmt_rate = 0.02
    perf_rate = 0.20
    gross_returns = [-0.10, 0.15, 0.20]

    for yr, r in enumerate(gross_returns, start=1):
        gross_end = nav * (1.0 + r)
        mgmt_fee = gross_end * mgmt_rate
        after_mgmt = gross_end - mgmt_fee
        perf_fee = max(0.0, after_mgmt - hwm) * perf_rate
        net_end = after_mgmt - perf_fee
        hwm = max(hwm, net_end)
        print(
            f"Year {yr} (Gross {r*100:+5.1f}%): Gross=${gross_end:6.2f} | "
            f"Mgmt=${mgmt_fee:4.2f} | Perf=${perf_fee:4.2f} | Net=${net_end:6.2f} | New HWM=${hwm:6.2f}"
        )
        nav = net_end


if __name__ == "__main__":
    run_pe_waterfall()
    run_hedge_fund_hwm()

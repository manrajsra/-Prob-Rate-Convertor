import streamlit as st
import numpy as np
import pandas as pd

st.set_page_config(
    page_title="Probability ↔ Rate Converter",
    page_icon="🔄",
    layout="centered",
)

st.title("Probability ↔ Rate Converter — For Cost-Effectiveness Analysis")
st.caption(
    "Convert event probabilities and hazard rates across cycle lengths "
    "for cost-effectiveness analysis. Assumes a **constant hazard rate**."
)
st.warning(
    "**Probabilities cannot be added — only rates can.** "
    "Always convert probabilities to rates before combining events across arms or time periods.",
    icon="⚠️",
)

# Time period definitions — all expressed in years
PERIODS: dict[str, float] = {
    "Annual (1 year)":      1.0,
    "6-monthly":            0.5,
    "Quarterly (3 months)": 0.25,
    "Monthly":              1 / 12,
    "Weekly":               1 / 52,
    "Daily":                1 / 365,
}
PERIOD_KEYS = list(PERIODS.keys()) + ["Custom"]


def period_input(label: str, default_index: int, key: str) -> float:
    """Render a period selector and return the chosen length in years."""
    choice = st.selectbox(label, PERIOD_KEYS, index=default_index, key=key)
    if choice == "Custom":
        return st.number_input(
            "Custom length (years)", min_value=1e-9, value=1.0,
            format="%.6f", key=key + "_custom",
        )
    return PERIODS[choice]


# ── ① Input ───────────────────────────────────────────────────────────────────
st.subheader("① Input")

input_type = st.radio("What do you have?", ["Probability", "Rate"], horizontal=True)

c1, c2 = st.columns(2)
rate: float | None = None
error: str | None = None

if input_type == "Probability":
    with c1:
        p_in = st.number_input(
            "Probability (0 – 1)",
            min_value=0.0, max_value=1.0,
            value=0.15, step=0.01, format="%.6f",
        )
    with c2:
        t_in = period_input("Over time period", default_index=0, key="t_in")

    if not (0.0 < p_in < 1.0):
        error = "Probability must be strictly between 0 and 1."
    else:
        rate = -np.log(1.0 - p_in) / t_in

else:  # Rate input
    with c1:
        r_in = st.number_input(
            "Rate value",
            min_value=0.0, value=0.1625, step=0.01, format="%.6f",
        )
    with c2:
        t_in = period_input("Per time period", default_index=0, key="t_in_r")

    if r_in <= 0.0:
        error = "Rate must be greater than 0."
    else:
        rate = r_in / t_in  # normalise to per-year rate

if error:
    st.error(error)
    st.stop()

assert rate is not None
st.info(f"Equivalent **annual rate**: {rate:.6f} per year")

# ── ② Hazard ratio (optional) ─────────────────────────────────────────────────
st.subheader("② Apply hazard ratio (optional)")

apply_hr = st.checkbox("Apply a hazard ratio to the rate")
if apply_hr:
    hr_col, _ = st.columns([1, 1])
    with hr_col:
        hr = st.number_input("Hazard ratio (HR)", min_value=1e-6, value=1.0, step=0.01, format="%.4f")
    rate = rate * hr
    st.info(f"Adjusted annual rate: **{rate:.6f}** per year  (HR = {hr})")

# ── ③ Target ─────────────────────────────────────────────────────────────────
st.subheader("③ Target cycle length")

col_target, _ = st.columns([1, 1])
with col_target:
    t_out = period_input("Convert to", default_index=2, key="t_out")  # default: quarterly

p_out = 1.0 - np.exp(-rate * t_out)
r_out = rate * t_out  # rate expressed per target cycle length

m1, m2 = st.columns(2)
m1.metric(label="Converted probability", value=f"{p_out:.6f}")
m2.metric(label="Rate (per cycle)", value=f"{r_out:.6f}")

with st.expander("Show formulas"):
    st.markdown("**Probability → rate:**")
    st.latex(r"r = \frac{-\ln(1 - p_{\text{in}})}{t_{\text{in}}}")
    st.markdown("**Apply hazard ratio (if used):**")
    st.latex(r"r_{\text{adj}} = r \times \text{HR}")
    st.markdown("**Rate per cycle:**")
    st.latex(r"r_{\text{cycle}} = r_{\text{adj}} \times t_{\text{out}}")
    st.markdown("**Rate → probability:**")
    st.latex(r"p_{\text{out}} = 1 - e^{-r_{\text{cycle}}}")
    st.markdown("**One-step shortcut (no HR):**")
    st.latex(r"p_{\text{out}} = 1 - (1 - p_{\text{in}})^{\,t_{\text{out}}\,/\,t_{\text{in}}}")

# ── ③ Conversion table ────────────────────────────────────────────────────────
st.subheader("④ All standard conversions")

rows = [
    {
        "Time period":          label,
        "Cycle length (years)": round(t, 8),
        "Rate (per cycle)":     round(rate * t, 8),
        "Probability":          round(1.0 - np.exp(-rate * t), 8),
    }
    for label, t in PERIODS.items()
]
st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

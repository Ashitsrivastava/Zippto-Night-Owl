
import pandas as pd
import numpy as np
from scipy import stats

df = pd.read_csv(
    "data/processed/ab_test_customer_metrics.csv"
)

control = df[df["experiment_group"] == "control"]
treatment = df[df["experiment_group"] == "free_delivery"]

metrics = [
    "total_orders_post",
    "delivered_orders_post",
    "delivered_gmv_post",
    "refunded_orders_post",
    "cancelled_orders_post",
    "delivered_discount_post",
    "delivered_delivery_fee_post",
    "total_orders_pre",
]

print("\n========== WELCH T-TEST RESULTS ==========")

for metric in metrics:

    a = control[metric].astype(float)
    b = treatment[metric].astype(float)

    result = stats.ttest_ind(
        b, a, equal_var=False
    )

    difference = b.mean() - a.mean()

    print(f"\nMetric: {metric}")
    print(f"Control mean: {a.mean():.4f}")
    print(f"Free delivery mean: {b.mean():.4f}")
    print(f"Difference: {difference:.4f}")
    print(f"P-value: {result.pvalue:.6f}")

    if result.pvalue < 0.05:
        print("Result: Statistically significant")
    else:
        print("Result: Not statistically significant")


# Active customer rate: two-proportion z-test
control_active = int(control["active_post"].sum())
treatment_active = int(treatment["active_post"].sum())

n_control = len(control)
n_treatment = len(treatment)

p_control = control_active / n_control
p_treatment = treatment_active / n_treatment

pooled = (
    control_active + treatment_active
) / (n_control + n_treatment)

se = np.sqrt(
    pooled * (1 - pooled) *
    (1/n_control + 1/n_treatment)
)

z_score = (p_treatment - p_control) / se

p_value = 2 * stats.norm.sf(abs(z_score))

print("\n========== ACTIVE CUSTOMER RATE TEST ==========")
print(f"Control rate: {p_control*100:.4f}%")
print(f"Free delivery rate: {p_treatment*100:.4f}%")
print(f"Difference: {(p_treatment-p_control)*100:.4f} percentage points")
print(f"Z-score: {z_score:.4f}")
print(f"P-value: {p_value:.6f}")

print("\nSIGNIFICANCE ANALYSIS COMPLETE")

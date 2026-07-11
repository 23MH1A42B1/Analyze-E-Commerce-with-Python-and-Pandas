import nbformat as nbf

nb = nbf.v4.new_notebook()

# Markdown cell 1
text1 = """\
# A/B Test Analysis for E-Commerce Checkout Optimization

This notebook performs a comprehensive analysis of an A/B test for a new e-commerce checkout page design. We aim to determine if the new design significantly improves key business metrics such as Conversion Rate, Average Order Value (AOV), and Revenue Per User (RPU).

## 1. Data Ingestion and Validation
First, we load the raw datasets and merge them into a single master DataFrame for analysis. We handle missing revenue values appropriately to avoid bias.
"""
nb.cells.append(nbf.v4.new_markdown_cell(text1))

# Code cell 1
code1 = """\
import pandas as pd
import numpy as np
import scipy.stats as stats
import statsmodels.api as sm
from statsmodels.stats.proportion import proportions_ztest, confint_proportions_2indep
import statsmodels.formula.api as smf
from statsmodels.stats.power import zt_ind_solve_power
import matplotlib.pyplot as plt
import seaborn as sns

# Set plotting style
sns.set_theme(style="whitegrid")

# Load datasets
users_df = pd.read_csv('../data/users.csv')
sessions_df = pd.read_csv('../data/sessions.csv')
conversions_df = pd.read_csv('../data/conversions.csv')

# Merge strategically
# Left join on user_id to keep all assigned users
master_df = pd.merge(users_df, conversions_df, on='user_id', how='left')
master_df = pd.merge(master_df, sessions_df[['user_id', 'steps_completed']], on='user_id', how='left')

# Handle missing revenue with 0.0 for users who did not convert
master_df['revenue'] = master_df['revenue'].fillna(0.0)

# Create a binary conversion flag
master_df['converted'] = np.where(master_df['revenue'] > 0, 1, 0)

# Display sample of the master dataset
master_df.head()
"""
nb.cells.append(nbf.v4.new_code_cell(code1))

# Markdown cell 2
text2 = """\
## 2. Experiment Validation (SRM & A/A Check)
Before analyzing the primary metrics, we must validate the integrity of the experiment.
### Sample Ratio Mismatch (SRM) Check
We will use a Chi-Squared Goodness of Fit test to ensure the actual traffic split does not significantly deviate from the expected 50/50 split.
"""
nb.cells.append(nbf.v4.new_markdown_cell(text2))

# Code cell 2
code2 = """\
# Calculate expected counts based on a 50/50 split
total_users = len(master_df)
expected_counts = [total_users / 2, total_users / 2]
observed_counts = master_df['group'].value_counts().reindex(['Control', 'Treatment']).values

# Perform Chi-Squared test
chi2_stat, p_val_srm = stats.chisquare(f_obs=observed_counts, f_exp=expected_counts)

print(f"Observed Splits: Control={observed_counts[0]}, Treatment={observed_counts[1]}")
print(f"SRM Chi-Square Statistic: {chi2_stat:.4f}")
print(f"SRM P-value: {p_val_srm:.4f}")

if p_val_srm < 0.01:
    print("WARNING: Sample Ratio Mismatch detected! The randomization mechanism may be flawed.")
else:
    print("SUCCESS: No Sample Ratio Mismatch detected. Randomization appears valid.")
"""
nb.cells.append(nbf.v4.new_code_cell(code2))

# Markdown cell 3
text3 = """\
### A/A Randomization Check
We will check if covariates like `device_type` and `traffic_source` are evenly distributed between the Control and Treatment groups using a Chi-Squared test of independence.
"""
nb.cells.append(nbf.v4.new_markdown_cell(text3))

# Code cell 3
code3 = """\
# Covariate Balance for Device Type
contingency_table_device = pd.crosstab(master_df['group'], master_df['device_type'])
chi2, p_val_device, dof, expected = stats.chi2_contingency(contingency_table_device)
print(f"Device Type Balance P-value: {p_val_device:.4f}")

# Covariate Balance for Traffic Source
contingency_table_source = pd.crosstab(master_df['group'], master_df['traffic_source'])
chi2, p_val_source, dof, expected = stats.chi2_contingency(contingency_table_source)
print(f"Traffic Source Balance P-value: {p_val_source:.4f}")

if p_val_device > 0.05 and p_val_source > 0.05:
    print("SUCCESS: Covariates are well balanced across groups.")
else:
    print("WARNING: Covariates are not balanced! Check assignment logic.")
"""
nb.cells.append(nbf.v4.new_code_cell(code3))


# Markdown cell 4
text4 = """\
## 3. Primary Metric Analysis (Conversion Rate)
We will perform a 2-Proportion Z-Test to evaluate the impact of the new checkout design on the Conversion Rate.
**Hypotheses:**
*   $H_0$: $CR_{treatment} = CR_{control}$
*   $H_A$: $CR_{treatment} \neq CR_{control}$
"""
nb.cells.append(nbf.v4.new_markdown_cell(text4))

# Code cell 4
code4 = """\
# Get counts of conversions and total observations
conversions = master_df.groupby('group')['converted'].sum().reindex(['Treatment', 'Control']).values
nobs = master_df.groupby('group')['user_id'].count().reindex(['Treatment', 'Control']).values

# Calculate Conversion Rates
cr_treatment = conversions[0] / nobs[0]
cr_control = conversions[1] / nobs[1]

# Perform 2-Proportion Z-Test
stat, p_value_cr = proportions_ztest(count=conversions, nobs=nobs, alternative='two-sided')

# Calculate 95% Confidence Interval for the difference in proportions
ci = confint_proportions_2indep(count1=conversions[0], nobs1=nobs[0], count2=conversions[1], nobs2=nobs[1], method='wald', compare='diff')

print(f"Control Conversion Rate: {cr_control:.4%}")
print(f"Treatment Conversion Rate: {cr_treatment:.4%}")
print(f"Absolute Lift: {(cr_treatment - cr_control):.4%}")
print(f"Relative Lift: {((cr_treatment - cr_control) / cr_control):.4%}")
print(f"Z-Statistic: {stat:.4f}, P-value: {p_value_cr:.4f}")
print(f"95% CI for the Difference: ({ci[0]:.4%}, {ci[1]:.4%})")

if p_value_cr < 0.05:
    print("Conclusion: Reject the null hypothesis. The difference in conversion rates is statistically significant.")
else:
    print("Conclusion: Fail to reject the null hypothesis. The difference is not statistically significant.")
"""
nb.cells.append(nbf.v4.new_code_cell(code4))


# Markdown cell 5
text5 = """\
## 4. Secondary Metrics (Average Order Value & Revenue Per User)
Revenue data is typically non-normal and heavily right-skewed. Because we want to compare average revenue per converting user (AOV), and we have a sufficiently large sample size, we can utilize Welch's t-test (unequal variances assumed). For robustness due to potential non-normality, we also apply the non-parametric Mann-Whitney U test.
"""
nb.cells.append(nbf.v4.new_markdown_cell(text5))

# Code cell 5
code5 = """\
# Filter to only converted users for AOV
buyers_df = master_df[master_df['converted'] == 1]
rev_treatment = buyers_df[buyers_df['group'] == 'Treatment']['revenue']
rev_control = buyers_df[buyers_df['group'] == 'Control']['revenue']

print(f"Control AOV: ${rev_control.mean():.2f}")
print(f"Treatment AOV: ${rev_treatment.mean():.2f}")

# Welch's t-test
t_stat, p_val_t = stats.ttest_ind(rev_treatment, rev_control, equal_var=False)
print(f"Welch's t-test P-value: {p_val_t:.4f}")

# Mann-Whitney U test
u_stat, p_val_mw = stats.mannwhitneyu(rev_treatment, rev_control, alternative='two-sided')
print(f"Mann-Whitney U test P-value: {p_val_mw:.4f}")
"""
nb.cells.append(nbf.v4.new_code_cell(code5))


# Markdown cell 6
text6 = """\
## 5. Statistical Power Analysis
We need to verify if our sample size was sufficient to detect a minimum detectable effect (MDE).
Let's assume the business cares about a 5% relative lift on the Control conversion rate.
"""
nb.cells.append(nbf.v4.new_markdown_cell(text6))

# Code cell 6
code6 = """\
# Parameters
mde_relative = 0.05
baseline_cr = cr_control
mde_absolute = baseline_cr * mde_relative
alpha = 0.05
power = 0.80

# Effect size calculation for two proportions
import statsmodels.stats.proportion as prop
effect_size = prop.proportion_effectsize(baseline_cr + mde_absolute, baseline_cr)

# Calculate required sample size
required_n = zt_ind_solve_power(effect_size=effect_size, nobs1=None, alpha=alpha, power=power, ratio=1.0)

print(f"Required sample size per group for a {mde_relative*100}% relative lift: {np.ceil(required_n):.0f}")
print(f"Actual sample size per group: {nobs[1]:.0f}")

if nobs[1] >= required_n:
    print("Conclusion: The test is adequately powered.")
else:
    print("Conclusion: The test is underpowered to detect this specific MDE.")
"""
nb.cells.append(nbf.v4.new_code_cell(code6))


# Markdown cell 7
text7 = """\
## 6. Segment Analysis and Logistic Regression
To uncover heterogeneous treatment effects and control for covariates, we segment the data by device type and use logistic regression.
"""
nb.cells.append(nbf.v4.new_markdown_cell(text7))

# Code cell 7
code7 = """\
# Segment Analysis: Conversion Rate by Device Type
for device in master_df['device_type'].unique():
    subset = master_df[master_df['device_type'] == device]
    conv = subset.groupby('group')['converted'].sum().reindex(['Treatment', 'Control']).values
    n = subset.groupby('group')['user_id'].count().reindex(['Treatment', 'Control']).values
    
    stat, p = proportions_ztest(count=conv, nobs=n, alternative='two-sided')
    cr_t = conv[0] / n[0]
    cr_c = conv[1] / n[1]
    
    print(f"--- Device: {device} ---")
    print(f"Control CR: {cr_c:.4%}, Treatment CR: {cr_t:.4%}")
    print(f"P-value: {p:.4f}")
    if p < 0.05:
         print("Significant difference!")
    print()

# Logistic Regression
# Prepare DataFrame
model_df = master_df.copy()
model_df['treatment_flag'] = np.where(model_df['group'] == 'Treatment', 1, 0)

# Fit logistic regression model
formula = 'converted ~ treatment_flag + C(device_type) + C(traffic_source) + user_tenure'
model = smf.logit(formula=formula, data=model_df).fit(disp=0)

print(model.summary())
print("\\nOdds Ratios:")
print(np.exp(model.params))
"""
nb.cells.append(nbf.v4.new_code_cell(code7))

# Markdown cell 8
text8 = """\
## 7. Data Visualization
Visualizing the primary metrics with 95% Confidence Intervals and funnel drop-off rates.
"""
nb.cells.append(nbf.v4.new_markdown_cell(text8))

# Code cell 8
code8 = """\
# Visualization 1: Conversion Rate with CI
means = [cr_control, cr_treatment]
# Calculate standard error for proportions
se_control = np.sqrt(cr_control * (1 - cr_control) / nobs[1])
se_treatment = np.sqrt(cr_treatment * (1 - cr_treatment) / nobs[0])

# 95% CI is approx 1.96 * SE
ci_control = 1.96 * se_control
ci_treatment = 1.96 * se_treatment

fig, ax = plt.subplots(figsize=(8, 6))
bars = ax.bar(['Control', 'Treatment'], means, yerr=[ci_control, ci_treatment], capsize=10, color=['#1f77b4', '#ff7f0e'], alpha=0.8)

ax.set_ylabel('Conversion Rate')
ax.set_title('Conversion Rate by Group with 95% Confidence Intervals')
ax.set_ylim(0, max(means) + 0.02)

for bar in bars:
    yval = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2, yval + 0.005, f'{yval:.2%}', ha='center', va='bottom')

plt.show()

# Visualization 2: Funnel Drop-off
funnel_data = master_df.groupby(['group', 'steps_completed']).size().reset_index(name='count')
# Pivot to calculate cumulative counts backwards (since users who reached step 3 also completed step 2)
# Here, steps_completed is the HIGHEST step reached. Let's calculate total users passing through each stage.
funnel_summary = {'Control': [0,0,0,0], 'Treatment': [0,0,0,0]}
for g in ['Control', 'Treatment']:
    group_data = master_df[master_df['group'] == g]
    total = len(group_data)
    step1 = len(group_data[group_data['steps_completed'] >= 1])
    step2 = len(group_data[group_data['steps_completed'] >= 2])
    step3 = len(group_data[group_data['steps_completed'] == 3])
    funnel_summary[g] = [total, step1, step2, step3]

funnel_df = pd.DataFrame(funnel_summary, index=['0: Visit', '1: Add to Cart', '2: Checkout', '3: Purchase'])

fig, ax = plt.subplots(figsize=(10, 6))
funnel_df.plot(kind='bar', ax=ax, color=['#1f77b4', '#ff7f0e'], alpha=0.8)
ax.set_ylabel('Number of Users')
ax.set_title('Funnel Progression by Group')
plt.xticks(rotation=0)
plt.show()
"""
nb.cells.append(nbf.v4.new_code_cell(code8))

with open('c:/pdf/GPP/Analyze E-Commerce/notebooks/analysis.ipynb', 'w', encoding='utf-8') as f:
    nbf.write(nb, f)

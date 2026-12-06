create or replace view vw_ml_loan_features as
select
    c.customer_id,
    c.age,
    c.employment_status,
    c.education_level,
    c.experience,
    c.marital_status,
    c.number_of_dependents,
    c.home_ownership_status,
    c.job_tenure,

    f.annual_income,
    f.monthly_income,
    f.monthly_debt_payments,
    f.debt_to_income_ratio,
    f.savings_account_balance,
    f.checking_account_balance,
    f.total_assets,
    f.total_liabilities,
    f.net_worth,

    ch.credit_score,
    ch.credit_card_utilization_rate,
    ch.number_of_open_credit_lines,
    ch.number_of_credit_inquiries,
    ch.bankruptcy_history,
    ch.previous_loan_defaults,
    ch.payment_history,
    ch.length_of_credit_history,
    ch.utility_bills_payment_history,

    l.loan_amount,
    l.loan_duration,
    l.loan_purpose,
    l.base_interest_rate,
    l.interest_rate,
    l.monthly_loan_payment,
    l.total_debt_to_income_ratio,

    round((l.loan_amount / nullif(f.annual_income, 0))::numeric, 4) as loan_to_income_ratio,
    round((f.net_worth / nullif(l.loan_amount, 0))::numeric, 4) as net_worth_to_loan_ratio,
    round((l.monthly_loan_payment / nullif(f.monthly_income, 0))::numeric, 4) as monthly_payment_burden,

    l.loan_approved
from customers c
join financial_profiles f on c.customer_id = f.customer_id
join credit_histories ch on c.customer_id = ch.customer_id
join loan_applications l on c.customer_id = l.customer_id;
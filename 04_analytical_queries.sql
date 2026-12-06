with customer_loans as (
    select
        c.customer_id,
        c.employment_status,
        f.annual_income,
        l.loan_amount,
        l.loan_approved
    from customers c
    join financial_profiles f on c.customer_id = f.customer_id
    join loan_applications l on c.customer_id = l.customer_id
),
ranked_loans as (
    select
        customer_id,
        employment_status,
        annual_income,
        loan_amount,
        loan_approved,
        round((avg(loan_amount) over (partition by employment_status))::numeric, 2) as avg_group_loan,
        round((loan_amount - avg(loan_amount) over (partition by employment_status))::numeric, 2) as diff_from_avg,
        dense_rank() over (partition by employment_status order by loan_amount desc) as loan_rank
    from customer_loans
)
select
    employment_status,
    loan_rank,
    customer_id,
    annual_income,
    loan_amount,
    avg_group_loan,
    diff_from_avg,
    loan_approved
from ranked_loans
where loan_rank <= 3
order by employment_status, loan_rank;

with income_quartiles as (
    select
        f.customer_id,
        f.annual_income,
        l.loan_amount,
        l.loan_approved,
        ntile(4) over (order by f.annual_income asc) as income_quartile
    from financial_profiles f
    join loan_applications l on f.customer_id = l.customer_id
)
select
    income_quartile,
    count(*) as total_applications,
    round(min(annual_income)::numeric, 2) as min_income,
    round(max(annual_income)::numeric, 2) as max_income,
    round(avg(loan_amount)::numeric, 2) as avg_loan_amount,
    sum(case when loan_approved then 1 else 0 end) as approved_count,
    round(100.0 * sum(case when loan_approved then 1 else 0 end) / count(*), 2) as approval_rate_pct
from income_quartiles
group by income_quartile
order by income_quartile;

with credit_segments as (
    select
        ch.customer_id,
        ch.credit_score,
        ch.previous_loan_defaults,
        ch.bankruptcy_history,
        l.loan_amount,
        l.loan_approved,
        case
            when ch.credit_score < 580 then '1 - Low (<580)'
            when ch.credit_score between 580 and 669 then '2 - Fair (580-669)'
            when ch.credit_score between 670 and 739 then '3 - Good (670-739)'
            else '4 - Very Good (740+)'
        end as credit_tier
    from credit_histories ch
    join loan_applications l on ch.customer_id = l.customer_id
)
select
    credit_tier,
    count(*) as total_applications,
    round(avg(credit_score)::numeric, 1) as avg_credit_score,
    sum(case when previous_loan_defaults then 1 else 0 end) as defaulted_customers,
    sum(case when bankruptcy_history then 1 else 0 end) as bankruptcy_customers,
    round(avg(loan_amount)::numeric, 2) as avg_loan_amount,
    sum(case when loan_approved then 1 else 0 end) as approved_count,
    round(100.0 * sum(case when loan_approved then 1 else 0 end) / count(*), 2) as approval_rate_pct
from credit_segments
group by credit_tier
order by credit_tier;
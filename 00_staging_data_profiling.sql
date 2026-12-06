select
    column_name,
    data_type,
    is_nullable
from information_schema.columns
where table_schema = 'public'
  and table_name = 'loan'
order by ordinal_position;

alter table financial_loan rename to stg_loan_raw;

select count(*) as total_records from stg_loan_raw;

select
    min("ApplicationDate") as min_date,
    max("ApplicationDate") as max_date,
    min("Age") as min_age,
    max("Age") as max_age,
    min("CreditScore") as min_credit_score,
    max("CreditScore") as max_credit_score,
    count(*) filter (where "LoanApproved" not in (0, 1) or "LoanApproved" is null) as invalid_approvals
from stg_loan_raw;
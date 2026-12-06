create index if not exists idx_loan_applications_customer_id
on loan_applications (customer_id);

create index if not exists idx_loan_applications_date_approved
on loan_applications (application_date, loan_approved);

create index if not exists idx_loan_applications_rejected_recent
on loan_applications (application_date, customer_id)
where loan_approved = false;

create index if not exists idx_credit_histories_score
on credit_histories (credit_score);

analyze customers;
analyze financial_profiles;
analyze credit_histories;
analyze loan_applications;

explain (analyze, buffers)
select
    c.education_level,
    c.employment_status,
    count(la.application_id) as total_applications,
    round(avg(la.loan_amount), 2) as avg_loan_amount,
    round(avg(ch.credit_score), 1) as avg_credit_score
from customers c
inner join loan_applications la on c.customer_id = la.customer_id
inner join credit_histories ch on c.customer_id = ch.customer_id
where la.loan_approved = false
  and la.application_date >= '2020-01-01'
  and ch.credit_score < 600
group by c.education_level, c.employment_status
order by total_applications desc;

explain (analyze, buffers)
select
    c.customer_id,
    c.age,
    c.employment_status,
    ch.credit_score,
    la.application_date,
    la.loan_amount
from customers c
inner join loan_applications la on c.customer_id = la.customer_id
inner join credit_histories ch on c.customer_id = ch.customer_id
where la.loan_approved = false
  and la.application_date >= '2024-01-01'
  and ch.credit_score < 450;
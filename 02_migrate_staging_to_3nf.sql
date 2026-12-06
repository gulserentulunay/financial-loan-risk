begin;

truncate table loan_applications, credit_histories, financial_profiles, customers restart identity cascade;

insert into customers (
    source_raw_id,
    age,
    marital_status,
    education_level,
    employment_status,
    experience,
    job_tenure,
    home_ownership_status,
    number_of_dependents
)
select
    s.id,
    s."Age"::int,
    trim(s."MaritalStatus"),
    trim(s."EducationLevel"),
    trim(s."EmploymentStatus"),
    s."Experience"::int,
    s."JobTenure"::int,
    trim(s."HomeOwnershipStatus"),
    s."NumberOfDependents"::int
from stg_loan_raw s
order by s.id;

insert into financial_profiles (
    customer_id,
    annual_income,
    monthly_income,
    monthly_debt_payments,
    debt_to_income_ratio,
    savings_account_balance,
    checking_account_balance,
    total_assets,
    total_liabilities,
    net_worth
)
select
    c.customer_id,
    s."AnnualIncome"::numeric(12, 2),
    s."MonthlyIncome"::numeric(12, 2),
    s."MonthlyDebtPayments"::numeric(12, 2),
    s."DebtToIncomeRatio"::numeric(6, 4),
    s."SavingsAccountBalance"::numeric(12, 2),
    s."CheckingAccountBalance"::numeric(12, 2),
    s."TotalAssets"::numeric(14, 2),
    s."TotalLiabilities"::numeric(14, 2),
    s."NetWorth"::numeric(14, 2)
from stg_loan_raw s
inner join customers c on s.id = c.source_raw_id
order by s.id;

insert into credit_histories (
    customer_id,
    credit_score,
    credit_card_utilization_rate,
    number_of_open_credit_lines,
    number_of_credit_inquiries,
    length_of_credit_history,
    bankruptcy_history,
    previous_loan_defaults,
    payment_history,
    utility_bills_payment_history
)
select
    c.customer_id,
    s."CreditScore"::int,
    s."CreditCardUtilizationRate"::numeric(6, 4),
    s."NumberOfOpenCreditLines"::int,
    s."NumberOfCreditInquiries"::int,
    s."LengthOfCreditHistory"::int,
    s."BankruptcyHistory"::int::boolean,
    s."PreviousLoanDefaults"::int::boolean,
    s."PaymentHistory"::int,
    s."UtilityBillsPaymentHistory"::numeric(6, 4)
from stg_loan_raw s
inner join customers c on s.id = c.source_raw_id
order by s.id;

insert into loan_applications (
    customer_id,
    application_date,
    loan_amount,
    loan_duration,
    loan_purpose,
    base_interest_rate,
    interest_rate,
    monthly_loan_payment,
    total_debt_to_income_ratio,
    risk_score,
    loan_approved
)
select
    c.customer_id,
    s."ApplicationDate"::date,
    s."LoanAmount"::numeric(12, 2),
    s."LoanDuration"::int,
    trim(s."LoanPurpose"),
    s."BaseInterestRate"::numeric(6, 4),
    s."InterestRate"::numeric(6, 4),
    s."MonthlyLoanPayment"::numeric(12, 2),
    s."TotalDebtToIncomeRatio"::numeric(6, 4),
    s."RiskScore"::numeric(6, 2),
    s."LoanApproved"::int::boolean
from stg_loan_raw s
inner join customers c on s.id = c.source_raw_id
order by s.id;

commit;
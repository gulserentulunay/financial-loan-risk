begin;

drop table if exists loan_applications cascade;
drop table if exists credit_histories cascade;
drop table if exists financial_profiles cascade;
drop table if exists customers cascade;

create table customers (
    customer_id bigint generated always as identity primary key,
    source_raw_id int unique,
    age int not null check (age between 18 and 100),
    marital_status varchar(20) not null,
    education_level varchar(50) not null,
    employment_status varchar(30) not null,
    experience int not null check (experience >= 0),
    job_tenure int not null check (job_tenure >= 0),
    home_ownership_status varchar(30) not null,
    number_of_dependents int not null default 0 check (number_of_dependents >= 0),
    created_at timestamptz not null default now()
);

create table financial_profiles (
    profile_id bigint generated always as identity primary key,
    customer_id bigint not null unique references customers(customer_id) on delete cascade,
    annual_income numeric(12, 2) not null check (annual_income >= 0),
    monthly_income numeric(12, 2) not null check (monthly_income >= 0),
    monthly_debt_payments numeric(12, 2) not null check (monthly_debt_payments >= 0),
    debt_to_income_ratio numeric(6, 4) not null check (debt_to_income_ratio >= 0),
    savings_account_balance numeric(12, 2) not null default 0,
    checking_account_balance numeric(12, 2) not null default 0,
    total_assets numeric(14, 2) not null default 0,
    total_liabilities numeric(14, 2) not null default 0,
    net_worth numeric(14, 2) not null,
    updated_at timestamptz not null default now()
);

create table credit_histories (
    history_id bigint generated always as identity primary key,
    customer_id bigint not null unique references customers(customer_id) on delete cascade,
    credit_score int not null check (credit_score between 300 and 850),
    credit_card_utilization_rate numeric(6, 4) not null check (credit_card_utilization_rate between 0 and 1),
    number_of_open_credit_lines int not null default 0 check (number_of_open_credit_lines >= 0),
    number_of_credit_inquiries int not null default 0 check (number_of_credit_inquiries >= 0),
    length_of_credit_history int not null check (length_of_credit_history >= 0),
    bankruptcy_history boolean not null default false,
    previous_loan_defaults boolean not null default false,
    payment_history int not null check (payment_history >= 0),
    utility_bills_payment_history numeric(6, 4) not null check (utility_bills_payment_history between 0 and 1),
    updated_at timestamptz not null default now()
);

create table loan_applications (
    application_id bigint generated always as identity primary key,
    customer_id bigint not null references customers(customer_id) on delete restrict,
    application_date date not null,
    loan_amount numeric(12, 2) not null check (loan_amount > 0),
    loan_duration int not null check (loan_duration > 0),
    loan_purpose varchar(50) not null,
    base_interest_rate numeric(6, 4) not null check (base_interest_rate >= 0),
    interest_rate numeric(6, 4) not null check (interest_rate >= 0),
    monthly_loan_payment numeric(12, 2) not null check (monthly_loan_payment >= 0),
    total_debt_to_income_ratio numeric(6, 4) not null check (total_debt_to_income_ratio >= 0),
    risk_score numeric(6, 2),
    loan_approved boolean not null,
    created_at timestamptz not null default now()
);

-- risk_score hedef değişken sonrası türetildiği için ML katmanına alınmayacak
comment on column loan_applications.risk_score is 'Data leakage önlemi nedeniyle model eğitiminde kullanılmaz.';

commit;
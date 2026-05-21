create table if not exists bookings (
    id bigint generated always as identity primary key,
    patient_name text not null,
    phone_number text not null,
    scan_type text not null check (
        scan_type in ('XRAY', 'CTSCAN', 'USG')
    ),
    token_number integer not null,
    reporting_time timestamptz not null,
    spoken_token text not null default '',
    spoken_reporting_time text not null default '',
    booking_date date not null,
    is_paid boolean not null default false,
    is_completed boolean not null default false,
    reminder_sent boolean not null default false,
    reminder_sent_at timestamptz,
    reminder_execution_id text,
    created_at timestamptz not null default now(),
    constraint uq_booking_date_token unique (booking_date, token_number)
);

alter table bookings
add column if not exists reminder_sent boolean not null default false;

alter table bookings
add column if not exists reminder_sent_at timestamptz;

alter table bookings
add column if not exists reminder_execution_id text;

create index if not exists idx_bookings_booking_date on bookings (booking_date);

create index if not exists idx_bookings_scan_queue on bookings (
    booking_date,
    scan_type,
    reporting_time
);

create or replace function create_booking_slot(
  p_patient_name text,
  p_phone_number text,
  p_scan_type text,
  p_booking_date date,
  p_clinic_opening_hour integer,
  p_clinic_closing_hour integer,
  p_daily_limit integer,
  p_timezone text
)
returns bookings
language plpgsql
security definer
as $$
declare
  total_today integer;
  next_token integer;
  duration_minutes integer;
  opening_at timestamptz;
  closing_at timestamptz;
  now_at timestamptz;
  first_available_at timestamptz;
  minutes_after_opening numeric;
  slots_after_opening integer;
  latest_scan_reporting_time timestamptz;
  next_reporting_time timestamptz;
  inserted_booking bookings;
begin
  perform pg_advisory_xact_lock(hashtext(p_booking_date::text));

  select count(*) into total_today
  from bookings
  where booking_date = p_booking_date;

  if total_today >= p_daily_limit then
    return null;
  end if;

  duration_minutes := case p_scan_type
    when 'XRAY' then 10
    when 'CTSCAN' then 10
    when 'USG' then 25
    else null
  end;

  if duration_minutes is null then
    raise exception 'Invalid scan type: %', p_scan_type;
  end if;

  select max(reporting_time) into latest_scan_reporting_time
  from bookings
  where booking_date = p_booking_date
    and scan_type = p_scan_type;

  next_token := total_today + 1;
  opening_at := make_timestamptz(
    extract(year from p_booking_date)::integer,
    extract(month from p_booking_date)::integer,
    extract(day from p_booking_date)::integer,
    p_clinic_opening_hour,
    0,
    0,
    p_timezone
  );

  closing_at := make_timestamptz(
    extract(year from p_booking_date)::integer,
    extract(month from p_booking_date)::integer,
    extract(day from p_booking_date)::integer,
    p_clinic_closing_hour,
    0,
    0,
    p_timezone
  );

  now_at := now();

  if now_at <= opening_at then
    first_available_at := opening_at;
  else
    minutes_after_opening := extract(epoch from (now_at - opening_at)) / 60;
    slots_after_opening := ceiling(minutes_after_opening / duration_minutes);
    first_available_at := opening_at + (slots_after_opening * duration_minutes) * interval '1 minute';
  end if;

  if latest_scan_reporting_time is null then
    next_reporting_time := first_available_at;
  else
    next_reporting_time := greatest(
      latest_scan_reporting_time + duration_minutes * interval '1 minute',
      first_available_at
    );
  end if;

  -- Reject if next reporting time is at or after clinic closing time
  if next_reporting_time >= closing_at then
    return null;
  end if;

  insert into bookings (
    patient_name,
    phone_number,
    scan_type,
    token_number,
    reporting_time,
    booking_date
  )
  values (
    p_patient_name,
    p_phone_number,
    p_scan_type,
    next_token,
    next_reporting_time,
    p_booking_date
  )
  returning * into inserted_booking;

  return inserted_booking;
end;
$$;

create or replace function get_dashboard_summary(p_booking_date date)
  returns table(total_bookings integer, completed_bookings integer, paid_bookings integer)
  language sql
  security definer
  as $$
    select
      count(*) filter (where booking_date = p_booking_date) as total_bookings,
      count(*) filter (where booking_date = p_booking_date and is_completed) as completed_bookings,
      count(*) filter (where booking_date = p_booking_date and is_paid) as paid_bookings
    from bookings;
  $$;
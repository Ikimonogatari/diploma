-- Run this in Supabase SQL Editor after creating a new project

create table public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  role text not null default 'doctor' check (role in ('admin','doctor','patient')),
  full_name text,
  phone text,
  created_at timestamptz not null default now()
);

create table public.patients (
  id uuid primary key default gen_random_uuid(),
  patient_code text unique not null,
  full_name text not null,
  dob date,
  gender text,
  phone text,
  doctor_id uuid references public.profiles(id),
  created_at timestamptz not null default now()
);

create table public.diagnoses (
  id uuid primary key default gen_random_uuid(),
  patient_id uuid references public.patients(id) on delete cascade,
  doctor_id uuid references public.profiles(id),
  image_path text,
  gradcam_path text,
  predictions jsonb,
  top_labels text[],
  notes text,
  created_at timestamptz not null default now()
);

-- Row Level Security
alter table public.profiles  enable row level security;
alter table public.patients  enable row level security;
alter table public.diagnoses enable row level security;

-- Profiles: each user sees/edits their own row
create policy "profiles_own" on public.profiles
  for all using (auth.uid() = id);

-- Admins see all profiles
create policy "profiles_admin_all" on public.profiles
  for all using (
    exists (
      select 1 from public.profiles p2
      where p2.id = auth.uid() and p2.role = 'admin'
    )
  );

-- Patients: doctors see their own; admins see all
create policy "patients_doctor_own" on public.patients
  for all using (doctor_id = auth.uid());

create policy "patients_admin_all" on public.patients
  for all using (
    exists (
      select 1 from public.profiles p
      where p.id = auth.uid() and p.role = 'admin'
    )
  );

-- Diagnoses: doctors see their own; admins see all
create policy "diagnoses_doctor_own" on public.diagnoses
  for all using (doctor_id = auth.uid());

create policy "diagnoses_admin_all" on public.diagnoses
  for all using (
    exists (
      select 1 from public.profiles p
      where p.id = auth.uid() and p.role = 'admin'
    )
  );

-- Auto-create profile on first sign-up
create or replace function public.handle_new_user()
returns trigger language plpgsql security definer
as $$
begin
  insert into public.profiles (id, role)
  values (new.id, 'doctor');
  return new;
end;
$$;

create trigger on_auth_user_created
  after insert on auth.users
  for each row execute function public.handle_new_user();

-- Storage bucket for fundus images and Grad-CAM output
insert into storage.buckets (id, name, public) values ('images', 'images', true);

create policy "images_insert" on storage.objects
  for insert with check (bucket_id = 'images' and auth.role() = 'authenticated');

create policy "images_select" on storage.objects
  for select using (bucket_id = 'images');

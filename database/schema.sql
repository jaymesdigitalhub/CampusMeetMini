-- CAMPUS MEET MINI
-- Database schema

create extension if not exists pgcrypto;

-- 1. STUDENT PROFILES
create table public.profiles (
    id uuid primary key references auth.users(id) on delete cascade,
    full_name text not null,
    matric_number text not null unique,
    department text not null,
    role text not null default 'student'
        check (role in ('student', 'admin')),
    is_suspended boolean not null default false,
    created_at timestamptz not null default now()
);

-- 2. AUTOMATIC PROFILE CREATION
create or replace function public.handle_new_user()
returns trigger
language plpgsql
security definer
set search_path = ''
as $$
begin
    insert into public.profiles (
        id,
        full_name,
        matric_number,
        department,
        role
    )
    values (
        new.id,
        coalesce(new.raw_user_meta_data ->> 'full_name', ''),
        coalesce(new.raw_user_meta_data ->> 'matric_number', ''),
        coalesce(new.raw_user_meta_data ->> 'department', ''),
        'student'
    );

    return new;
end;
$$;

create trigger on_auth_user_created
after insert on auth.users
for each row execute procedure public.handle_new_user();

-- 3. STUDENT POSTS
create table public.posts (
    id uuid primary key default gen_random_uuid(),
    student_id uuid not null references public.profiles(id)
        on delete cascade,
    content text not null
        check (char_length(trim(content)) between 1 and 2000),
    created_at timestamptz not null default now()
);

-- 4. ENABLE ROW LEVEL SECURITY
alter table public.profiles enable row level security;
alter table public.posts enable row level security;

-- 5. PROFILE ACCESS
create policy "Students can view their own profile"
on public.profiles
for select
to authenticated
using (id = (select auth.uid()));

create policy "Students can update their own profile"
on public.profiles
for update
to authenticated
using (id = (select auth.uid()))
with check (id = (select auth.uid()));

-- Restrict which profile columns students can modify.
revoke update on public.profiles from authenticated;
grant update (full_name, department)
on public.profiles to authenticated;

grant select on public.profiles to authenticated;

-- 6. POST ACCESS
create policy "Active students can view posts"
on public.posts
for select
to authenticated
using (
    exists (
        select 1
        from public.profiles p
        where p.id = (select auth.uid())
        and p.is_suspended = false
    )
);

create policy "Active students can create their own posts"
on public.posts
for insert
to authenticated
with check (
    student_id = (select auth.uid())
    and exists (
        select 1
        from public.profiles p
        where p.id = (select auth.uid())
        and p.is_suspended = false
    )
);

create policy "Students can delete their own posts"
on public.posts
for delete
to authenticated
using (
    student_id = (select auth.uid())
    and exists (
        select 1
        from public.profiles p
        where p.id = (select auth.uid())
        and p.is_suspended = false
    )
);

grant select, insert, delete on public.posts to authenticated;

-- 7. PRIVATE DIRECTORY FUNCTION
-- Exposes only basic directory information.
create or replace function public.get_student_directory()
returns table (
    id uuid,
    full_name text,
    department text
)
language sql
stable
security definer
set search_path = ''
as $$
    select p.id, p.full_name, p.department
    from public.profiles p
    where p.role = 'student'
    and p.is_suspended = false
    and auth.uid() is not null
    and exists (
        select 1
        from public.profiles viewer
        where viewer.id = auth.uid()
        and viewer.role = 'student'
        and viewer.is_suspended = false
    );
$$;

revoke all on function public.get_student_directory() from public;
grant execute on function public.get_student_directory()
to authenticated;

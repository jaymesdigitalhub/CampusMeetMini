drop policy if exists "Active students can view their own profile"
on public.profiles;

drop policy if exists "Students can view their own profile"
on public.profiles;

create policy "Students can view their own profile"
on public.profiles
for select to authenticated
using (id = (select auth.uid()));

drop policy if exists "Active students can update their own profile"
on public.profiles;

create policy "Active students can update their own profile"
on public.profiles
for update to authenticated
using (id = (select auth.uid()) and is_suspended = false)
with check (id = (select auth.uid()) and is_suspended = false);

-- Restrict the student directory to active student accounts.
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
grant execute on function public.get_student_directory() to authenticated;

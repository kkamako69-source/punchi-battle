begin;

create schema if not exists private;
revoke all on schema private from public, anon, authenticated;
grant usage on schema private to authenticated;

create table if not exists private.moderators (
    user_id uuid primary key references auth.users(id) on delete cascade,
    role text not null check (role in ('admin', 'moderator')),
    created_at timestamptz not null default now(),
    created_by uuid references auth.users(id)
);
alter table private.moderators enable row level security;
revoke all on table private.moderators from public, anon, authenticated;
grant select on table private.moderators to authenticated;
drop policy if exists moderators_read_self on private.moderators;
create policy moderators_read_self
on private.moderators
for select
to authenticated
using (user_id = (select auth.uid()));

create table if not exists private.moderation_audit (
    id uuid primary key default gen_random_uuid(),
    actor_id uuid references auth.users(id) on delete set null,
    target_table text not null check (target_table in ('themes', 'entries', 'comments', 'reports')),
    target_id uuid not null,
    action text not null check (action in ('theme_created', 'theme_activation_changed', 'entry_status_changed', 'comment_status_changed', 'report_status_changed')),
    from_state text,
    to_state text,
    created_at timestamptz not null default now()
);
alter table private.moderation_audit enable row level security;
revoke all on table private.moderation_audit from public, anon, authenticated;

create or replace function public.is_moderator()
returns boolean
language sql
stable
security invoker
set search_path = ''
as $$
    select
        exists (
            select 1
            from private.moderators m
            where m.user_id = (select auth.uid())
              and m.role in ('admin', 'moderator')
        )
        and exists (
            select 1
            from public.account_consents ac
            where ac.user_id = (select auth.uid())
              and ac.consent_code = 'privacy_policy'
              and ac.policy_version = 'PB-PRIVACY-2026-11-V1'
        );
$$;
revoke all on function public.is_moderator() from public, anon;
grant execute on function public.is_moderator() to authenticated;

drop policy if exists themes_moderator_read_all on public.themes;
create policy themes_moderator_read_all
on public.themes
for select
to authenticated
using (public.is_moderator());

drop policy if exists themes_moderator_insert on public.themes;
create policy themes_moderator_insert
on public.themes
for insert
to authenticated
with check (public.is_moderator());

drop policy if exists themes_moderator_update on public.themes;
create policy themes_moderator_update
on public.themes
for update
to authenticated
using (public.is_moderator())
with check (public.is_moderator());

grant insert (slug, title, description, is_active, opens_at, closes_at)
    on public.themes to authenticated;
grant update (slug, title, description, is_active, opens_at, closes_at)
    on public.themes to authenticated;

drop policy if exists entries_moderator_read_all on public.entries;
create policy entries_moderator_read_all
on public.entries
for select
to authenticated
using (public.is_moderator());

drop policy if exists entries_moderator_update_status on public.entries;
create policy entries_moderator_update_status
on public.entries
for update
to authenticated
using (public.is_moderator())
with check (public.is_moderator());

grant update (status) on public.entries to authenticated;

drop policy if exists comments_moderator_read_all on public.comments;
create policy comments_moderator_read_all
on public.comments
for select
to authenticated
using (public.is_moderator());

drop policy if exists comments_moderator_update_status on public.comments;
create policy comments_moderator_update_status
on public.comments
for update
to authenticated
using (public.is_moderator())
with check (public.is_moderator());

grant update (status) on public.comments to authenticated;

drop policy if exists reports_moderator_read_all on public.reports;
create policy reports_moderator_read_all
on public.reports
for select
to authenticated
using (public.is_moderator());

drop policy if exists reports_moderator_update_status on public.reports;
create policy reports_moderator_update_status
on public.reports
for update
to authenticated
using (public.is_moderator())
with check (public.is_moderator());

grant update (status) on public.reports to authenticated;

create or replace function private.record_moderation_event()
returns trigger
language plpgsql
security definer
set search_path = ''
as $$
declare
    target uuid;
    previous_state text;
    next_state text;
    event_action text;
begin
    target := new.id;

    if tg_table_name = 'themes' then
        if tg_op = 'INSERT' then
            event_action := 'theme_created';
            next_state := case when new.is_active then 'active' else 'inactive' end;
        elsif old.is_active is distinct from new.is_active then
            event_action := 'theme_activation_changed';
            previous_state := case when old.is_active then 'active' else 'inactive' end;
            next_state := case when new.is_active then 'active' else 'inactive' end;
        else
            return new;
        end if;
    else
        previous_state := old.status;
        next_state := new.status;
        if previous_state is not distinct from next_state then
            return new;
        end if;
        event_action := case tg_table_name
            when 'entries' then 'entry_status_changed'
            when 'comments' then 'comment_status_changed'
            when 'reports' then 'report_status_changed'
        end;
    end if;

    insert into private.moderation_audit (
        actor_id, target_table, target_id, action, from_state, to_state
    ) values (
        auth.uid(), tg_table_name, target, event_action, previous_state, next_state
    );

    return new;
end;
$$;
revoke all on function private.record_moderation_event() from public, anon, authenticated;

drop trigger if exists themes_moderation_audit on public.themes;
create trigger themes_moderation_audit
after insert or update of is_active on public.themes
for each row execute function private.record_moderation_event();

drop trigger if exists entries_moderation_audit on public.entries;
create trigger entries_moderation_audit
after update of status on public.entries
for each row execute function private.record_moderation_event();

drop trigger if exists comments_moderation_audit on public.comments;
create trigger comments_moderation_audit
after update of status on public.comments
for each row execute function private.record_moderation_event();

drop trigger if exists reports_moderation_audit on public.reports;
create trigger reports_moderation_audit
after update of status on public.reports
for each row execute function private.record_moderation_event();

commit;

begin;

drop policy if exists themes_moderator_read_all on public.themes;
drop policy if exists themes_read_active on public.themes;
create policy themes_read_active
on public.themes
for select
to authenticated
using (
    (
        is_active = true
        and (opens_at is null or opens_at <= now())
        and (closes_at is null or closes_at > now())
        and exists (
            select 1
            from public.account_consents ac
            where ac.user_id = (select auth.uid())
              and ac.consent_code = 'privacy_policy'
              and ac.policy_version = 'PB-PRIVACY-2026-11-V1'
        )
    )
    or public.is_moderator()
);

drop policy if exists entries_moderator_read_all on public.entries;
drop policy if exists entries_read_published_or_own on public.entries;
create policy entries_read_published_or_own
on public.entries
for select
to authenticated
using (
    (
        (status = 'published' or author_id = (select auth.uid()))
        and exists (
            select 1
            from public.account_consents ac
            where ac.user_id = (select auth.uid())
              and ac.consent_code = 'privacy_policy'
              and ac.policy_version = 'PB-PRIVACY-2026-11-V1'
        )
    )
    or public.is_moderator()
);

drop policy if exists entries_moderator_update_status on public.entries;
drop policy if exists entries_edit_own_pending on public.entries;
create policy entries_edit_own_pending
on public.entries
for update
to authenticated
using (
    (
        author_id = (select auth.uid())
        and status = 'pending'
        and exists (
            select 1
            from public.account_consents ac
            where ac.user_id = (select auth.uid())
              and ac.consent_code = 'privacy_policy'
              and ac.policy_version = 'PB-PRIVACY-2026-11-V1'
        )
    )
    or public.is_moderator()
)
with check (
    (
        author_id = (select auth.uid())
        and status = 'pending'
        and exists (
            select 1
            from public.themes t
            where t.id = entries.theme_id
              and t.is_active = true
              and (t.opens_at is null or t.opens_at <= now())
              and (t.closes_at is null or t.closes_at > now())
        )
        and exists (
            select 1
            from public.account_consents ac
            where ac.user_id = (select auth.uid())
              and ac.consent_code = 'privacy_policy'
              and ac.policy_version = 'PB-PRIVACY-2026-11-V1'
        )
    )
    or (
        public.is_moderator()
        and status in ('pending', 'published', 'hidden')
    )
);

drop policy if exists comments_moderator_read_all on public.comments;
drop policy if exists comments_read_published_or_own on public.comments;
create policy comments_read_published_or_own
on public.comments
for select
to authenticated
using (
    (
        (status = 'published' or author_id = (select auth.uid()))
        and exists (
            select 1
            from public.account_consents ac
            where ac.user_id = (select auth.uid())
              and ac.consent_code = 'privacy_policy'
              and ac.policy_version = 'PB-PRIVACY-2026-11-V1'
        )
    )
    or public.is_moderator()
);

drop policy if exists reports_moderator_read_all on public.reports;
drop policy if exists reports_read_own on public.reports;
create policy reports_read_own
on public.reports
for select
to authenticated
using (
    (
        reporter_id = (select auth.uid())
        and exists (
            select 1
            from public.account_consents ac
            where ac.user_id = (select auth.uid())
              and ac.consent_code = 'privacy_policy'
              and ac.policy_version = 'PB-PRIVACY-2026-11-V1'
        )
    )
    or public.is_moderator()
);

create index if not exists moderators_created_by_idx
    on private.moderators (created_by);
create index if not exists moderation_audit_actor_created_idx
    on private.moderation_audit (actor_id, created_at desc);

commit;

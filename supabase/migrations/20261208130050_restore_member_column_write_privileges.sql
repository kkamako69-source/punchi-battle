-- Restore only the exact write columns used by the member application.
begin;

grant insert (id, username, display_name)
    on public.profiles to authenticated;
grant update (username, display_name, bio, avatar_url)
    on public.profiles to authenticated;

grant insert (author_id, theme_id, body)
    on public.entries to authenticated;
grant update (body, theme_id)
    on public.entries to authenticated;

grant insert (entry_id, voter_id)
    on public.votes to authenticated;

grant insert (entry_id, author_id, body)
    on public.comments to authenticated;

grant insert (reporter_id, target_type, target_id, category, details)
    on public.reports to authenticated;

grant insert (user_id, backup_email, phone_e164, country_iso2)
    on public.profile_contacts to authenticated;
grant update (backup_email, phone_e164, country_iso2)
    on public.profile_contacts to authenticated;

grant insert (user_id, consent_code, policy_version)
    on public.account_consents to authenticated;

commit;

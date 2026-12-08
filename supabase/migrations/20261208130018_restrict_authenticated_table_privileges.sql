-- Remove inherited table-level capabilities that normal members do not need.
-- Column write grants are restored by the immediately following migration.
begin;

revoke all privileges on table
    public.profiles,
    public.themes,
    public.entries,
    public.votes,
    public.comments,
    public.reports,
    public.profile_contacts,
    public.account_consents
from authenticated;

grant select on table
    public.profiles,
    public.themes,
    public.entries,
    public.votes,
    public.comments,
    public.reports,
    public.profile_contacts,
    public.account_consents
to authenticated;

grant delete on table
    public.entries,
    public.votes,
    public.comments,
    public.profile_contacts
to authenticated;

commit;

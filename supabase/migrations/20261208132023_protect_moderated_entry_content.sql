-- A moderator may approve/hide any entry, but only its author may
-- change the text or target theme while the entry is still pending.
begin;

create or replace function private.protect_entry_content_updates()
returns trigger
language plpgsql
security invoker
set search_path = ''
as $$
begin
    if (
        new.body is distinct from old.body
        or new.theme_id is distinct from old.theme_id
    ) and not (
        old.author_id = auth.uid()
        and old.status = 'pending'
    ) then
        raise exception
            using message = 'Seul l’auteur peut modifier le texte de sa participation encore en attente.',
                  errcode = '42501';
    end if;

    return new;
end;
$$;

revoke all on function private.protect_entry_content_updates() from public, anon, authenticated;

drop trigger if exists entries_protect_content_updates on public.entries;
create trigger entries_protect_content_updates
before update of body, theme_id on public.entries
for each row execute function private.protect_entry_content_updates();

commit;

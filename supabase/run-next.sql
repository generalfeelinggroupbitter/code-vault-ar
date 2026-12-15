-- Code: run this whole file once in Supabase (SQL Editor → New query → paste → Run). Safe to run again.
-- 5. Gallery: AR photos people post (public, so friends see them on your profile)
create table if not exists public.posts (
  id uuid primary key,
  user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  code text not null,
  place text not null default '',
  path text not null,
  slab text not null default '',
  created_at timestamptz not null default now()
);
alter table public.posts enable row level security;
drop policy if exists "posts are public" on public.posts;
drop policy if exists "own posts add" on public.posts;
drop policy if exists "own posts remove" on public.posts;
create policy "posts are public" on public.posts for select using (true);
create policy "own posts add"    on public.posts for insert with check (auth.uid() = user_id);
create policy "own posts remove" on public.posts for delete using (auth.uid() = user_id);
grant select on public.posts to anon, authenticated;
grant insert, delete on public.posts to authenticated;
insert into storage.buckets (id, name, public) values ('gallery', 'gallery', true) on conflict (id) do nothing;
drop policy if exists "own gallery add" on storage.objects;
drop policy if exists "own gallery remove" on storage.objects;
create policy "own gallery add"    on storage.objects for insert with check (bucket_id = 'gallery' and (storage.foldername(name))[1] = auth.uid()::text);
create policy "own gallery remove" on storage.objects for delete using (bucket_id = 'gallery' and (storage.foldername(name))[1] = auth.uid()::text);

-- 6. Photo descriptions you can add or change later
alter table public.posts add column if not exists caption text not null default '';
drop policy if exists "own posts change" on public.posts;
create policy "own posts change" on public.posts for update using (auth.uid() = user_id) with check (auth.uid() = user_id);
grant update on public.posts to authenticated;

-- 7. Safety limits: photos only, 15 MB max each, and short text on gallery posts
update storage.buckets set file_size_limit = 15728640, allowed_mime_types = array['image/jpeg','image/png','image/webp','image/heic'] where id in ('gallery', 'slabs');
alter table public.posts drop constraint if exists posts_text_short;
alter table public.posts add constraint posts_text_short check (char_length(caption) <= 500 and char_length(place) <= 80) not valid;

-- 8. Shared social: people you can find, follows (crew), bases with live chat, and direct messages
--    Everyone signed in can see the people list and public bases. Chats are readable only by their members.

-- people: the public card for each Code Name (picture, bio, Instagram, who can message you)
create table if not exists public.people (
  user_id uuid primary key default auth.uid() references auth.users on delete cascade,
  code text unique not null check (char_length(code) between 2 and 24),
  pic text not null default '' check (char_length(pic) < 120000),
  bio text not null default '' check (char_length(bio) <= 300),
  ig text not null default '' check (char_length(ig) <= 60),
  dm text not null default 'crew' check (dm in ('everyone','crew','allow','nobody')),
  allows text[] not null default '{}',
  visibility text not null default 'crew' check (char_length(visibility) <= 12),
  slabs int not null default 0,
  thumbs text[] not null default '{}',
  showcase jsonb not null default '[]' check (octet_length(showcase::text) < 60000),
  updated_at timestamptz not null default now()
);
alter table public.people enable row level security;
drop policy if exists "people are listed" on public.people;
drop policy if exists "own person add" on public.people;
drop policy if exists "own person change" on public.people;
create policy "people are listed" on public.people for select to authenticated using (true);
create policy "own person add"    on public.people for insert to authenticated with check (user_id = auth.uid());
create policy "own person change" on public.people for update to authenticated using (user_id = auth.uid()) with check (user_id = auth.uid());

-- follows: you follow someone; two-way follows (or following a public vault) make them your crew
create table if not exists public.follows (
  follower uuid not null default auth.uid() references auth.users on delete cascade,
  followee uuid not null references auth.users on delete cascade,
  created_at timestamptz not null default now(),
  primary key (follower, followee),
  check (follower <> followee)
);
alter table public.follows enable row level security;
drop policy if exists "see your follows" on public.follows;
drop policy if exists "follow someone" on public.follows;
drop policy if exists "unfollow or deny" on public.follows;
create policy "see your follows" on public.follows for select to authenticated using (follower = auth.uid() or followee = auth.uid());
create policy "follow someone"   on public.follows for insert to authenticated with check (follower = auth.uid());
create policy "unfollow or deny" on public.follows for delete to authenticated using (follower = auth.uid() or followee = auth.uid());

-- bases
create table if not exists public.bases (
  id text primary key check (char_length(id) between 3 and 60),
  name text not null check (char_length(name) between 3 and 32),
  about text not null default '' check (char_length(about) <= 140),
  visibility text not null default 'public' check (visibility in ('public','private')),
  color text not null default '#111111' check (color ~ '^#[0-9a-fA-F]{6}$'),
  icon text not null default '' check (char_length(icon) <= 4),
  pic text not null default '' check (char_length(pic) < 120000),
  theme text not null default '' check (char_length(theme) <= 20),
  created_by uuid not null default auth.uid() references auth.users on delete cascade,
  created_at timestamptz not null default now()
);
create table if not exists public.base_members (
  base_id text not null references public.bases on delete cascade,
  user_id uuid not null default auth.uid() references auth.users on delete cascade,
  code text not null default '',
  joined_at timestamptz not null default now(),
  primary key (base_id, user_id)
);
create table if not exists public.base_keys (
  base_id text primary key references public.bases on delete cascade,
  key text unique not null check (char_length(key) between 6 and 40)
);
create table if not exists public.base_messages (
  id bigint generated always as identity primary key,
  base_id text not null references public.bases on delete cascade,
  user_id uuid not null default auth.uid() references auth.users on delete cascade,
  code text not null default '',
  text text not null check (char_length(text) between 1 and 500),
  at timestamptz not null default now()
);
create index if not exists base_messages_by_base on public.base_messages (base_id, at desc);

create or replace function public.is_member(b text) returns boolean language sql stable security definer set search_path = public as
$$ select exists (select 1 from base_members where base_id = b and user_id = auth.uid()) $$;

alter table public.bases enable row level security;
alter table public.base_members enable row level security;
alter table public.base_keys enable row level security;
alter table public.base_messages enable row level security;
drop policy if exists "see bases" on public.bases;
drop policy if exists "make a base" on public.bases;
drop policy if exists "change your base" on public.bases;
drop policy if exists "delete your base" on public.bases;
create policy "see bases"        on public.bases for select to authenticated using (visibility = 'public' or created_by = auth.uid() or public.is_member(id));
create policy "make a base"      on public.bases for insert to authenticated with check (created_by = auth.uid());
create policy "change your base" on public.bases for update to authenticated using (created_by = auth.uid()) with check (created_by = auth.uid());
create policy "delete your base" on public.bases for delete to authenticated using (created_by = auth.uid());
drop policy if exists "see members" on public.base_members;
drop policy if exists "join public" on public.base_members;
drop policy if exists "leave" on public.base_members;
create policy "see members" on public.base_members for select to authenticated using (public.is_member(base_id) or exists (select 1 from public.bases b where b.id = base_id and b.visibility = 'public'));
create policy "join public" on public.base_members for insert to authenticated with check (user_id = auth.uid() and exists (select 1 from public.bases b where b.id = base_id and (b.visibility = 'public' or b.created_by = auth.uid())));
create policy "leave"       on public.base_members for delete to authenticated using (user_id = auth.uid());
drop policy if exists "creator sees key" on public.base_keys;
drop policy if exists "creator sets key" on public.base_keys;
create policy "creator sees key" on public.base_keys for select to authenticated using (exists (select 1 from public.bases b where b.id = base_id and b.created_by = auth.uid()));
create policy "creator sets key" on public.base_keys for insert to authenticated with check (exists (select 1 from public.bases b where b.id = base_id and b.created_by = auth.uid()));
drop policy if exists "members read chat" on public.base_messages;
drop policy if exists "members write chat" on public.base_messages;
create policy "members read chat"  on public.base_messages for select to authenticated using (public.is_member(base_id));
create policy "members write chat" on public.base_messages for insert to authenticated with check (user_id = auth.uid() and public.is_member(base_id));

-- joining a private base: only with its key (the key itself is never shown to non-members)
create or replace function public.join_with_key(k text) returns text language plpgsql security definer set search_path = public as $$
declare b text; c text;
begin
  if auth.uid() is null then return null; end if;
  select base_id into b from base_keys where upper(regexp_replace(key, '[^A-Za-z0-9]', '', 'g')) = upper(regexp_replace(k, '[^A-Za-z0-9]', '', 'g'));
  if b is null then return null; end if;
  select code into c from people where user_id = auth.uid();
  insert into base_members (base_id, user_id, code) values (b, auth.uid(), coalesce(c, '')) on conflict do nothing;
  return b;
end $$;

-- direct messages: only the two people in a chat can read it; sending respects the other person's message setting
create table if not exists public.dms (
  id bigint generated always as identity primary key,
  from_id uuid not null default auth.uid() references auth.users on delete cascade,
  to_id uuid not null references auth.users on delete cascade,
  text text not null check (char_length(text) between 1 and 500),
  at timestamptz not null default now()
);
create index if not exists dms_by_pair on public.dms (from_id, to_id, at desc);
create or replace function public.can_dm(t uuid) returns boolean language sql stable security definer set search_path = public as $$
  select coalesce((select case p.dm
    when 'everyone' then true
    when 'crew' then exists (select 1 from follows where follower = t and followee = auth.uid())
    when 'allow' then (select code from people where user_id = auth.uid()) = any (p.allows)
    else false end from people p where p.user_id = t), false)
$$;
alter table public.dms enable row level security;
drop policy if exists "read your messages" on public.dms;
drop policy if exists "send a message" on public.dms;
create policy "read your messages" on public.dms for select to authenticated using (from_id = auth.uid() or to_id = auth.uid());
create policy "send a message"     on public.dms for insert to authenticated with check (from_id = auth.uid() and public.can_dm(to_id));

grant select, insert, update on public.people to authenticated;
grant select, insert, delete on public.follows to authenticated;
grant select, insert, update, delete on public.bases to authenticated;
grant select, insert, delete on public.base_members to authenticated;
grant select, insert on public.base_keys to authenticated;
grant select, insert on public.base_messages to authenticated;
grant select, insert on public.dms to authenticated;
grant execute on function public.is_member(text), public.join_with_key(text), public.can_dm(uuid) to authenticated;

-- 8. Threads in bases, Reddit style (owner, 9 Dec 2026): members start threads, comment and upvote; anyone who can see a public base can read.
create table if not exists public.base_threads (
  id bigint generated always as identity primary key,
  base_id text not null references public.bases on delete cascade,
  user_id uuid not null default auth.uid() references auth.users on delete cascade,
  code text not null default '',
  title text not null check (char_length(title) between 1 and 120),
  body text not null default '' check (char_length(body) <= 2000),
  at timestamptz not null default now()
);
create index if not exists base_threads_by_base on public.base_threads (base_id, at desc);
create table if not exists public.thread_comments (
  id bigint generated always as identity primary key,
  thread_id bigint not null references public.base_threads on delete cascade,
  base_id text not null references public.bases on delete cascade,
  user_id uuid not null default auth.uid() references auth.users on delete cascade,
  code text not null default '',
  text text not null check (char_length(text) between 1 and 1000),
  at timestamptz not null default now()
);
create index if not exists thread_comments_by_base on public.thread_comments (base_id, at);
create table if not exists public.thread_votes (
  thread_id bigint not null references public.base_threads on delete cascade,
  base_id text not null references public.bases on delete cascade,
  user_id uuid not null default auth.uid() references auth.users on delete cascade,
  code text not null default '',
  primary key (thread_id, user_id)
);
create or replace function public.can_read_base(b text) returns boolean language sql stable security definer set search_path = public as
$$ select public.is_member(b) or exists (select 1 from bases where id = b and visibility = 'public') $$;
grant execute on function public.can_read_base(text) to authenticated;
alter table public.base_threads enable row level security;
alter table public.thread_comments enable row level security;
alter table public.thread_votes enable row level security;
drop policy if exists "read threads" on public.base_threads;
drop policy if exists "members start threads" on public.base_threads;
drop policy if exists "own threads remove" on public.base_threads;
create policy "read threads" on public.base_threads for select to authenticated using (public.can_read_base(base_id));
create policy "members start threads" on public.base_threads for insert to authenticated with check (user_id = auth.uid() and public.is_member(base_id));
create policy "own threads remove" on public.base_threads for delete to authenticated using (user_id = auth.uid());
drop policy if exists "read comments" on public.thread_comments;
drop policy if exists "members comment" on public.thread_comments;
drop policy if exists "own comments remove" on public.thread_comments;
create policy "read comments" on public.thread_comments for select to authenticated using (public.can_read_base(base_id));
create policy "members comment" on public.thread_comments for insert to authenticated with check (user_id = auth.uid() and public.is_member(base_id));
create policy "own comments remove" on public.thread_comments for delete to authenticated using (user_id = auth.uid());
drop policy if exists "read votes" on public.thread_votes;
drop policy if exists "members vote" on public.thread_votes;
drop policy if exists "own votes remove" on public.thread_votes;
create policy "read votes" on public.thread_votes for select to authenticated using (public.can_read_base(base_id));
create policy "members vote" on public.thread_votes for insert to authenticated with check (user_id = auth.uid() and public.is_member(base_id));
create policy "own votes remove" on public.thread_votes for delete to authenticated using (user_id = auth.uid());
grant select, insert, delete on public.base_threads, public.thread_comments, public.thread_votes to authenticated;

-- 9. Topic of the day and polls (owner, 9 Dec 2026): a base owner pins one thread, or starts a poll that members vote on.
alter table public.bases add column if not exists pinned bigint;
alter table public.base_threads add column if not exists kind text not null default 'post' check (kind in ('post', 'poll'));
alter table public.base_threads add column if not exists options jsonb not null default '[]'::jsonb;
drop policy if exists "members start threads" on public.base_threads;
create policy "members start threads" on public.base_threads for insert to authenticated with check (user_id = auth.uid() and public.is_member(base_id)
  and (kind = 'post' or exists (select 1 from public.bases b where b.id = base_id and b.created_by = auth.uid())));
create table if not exists public.poll_votes (
  thread_id bigint not null references public.base_threads on delete cascade,
  base_id text not null references public.bases on delete cascade,
  user_id uuid not null default auth.uid() references auth.users on delete cascade,
  code text not null default '',
  choice int not null check (choice between 0 and 9),
  primary key (thread_id, user_id)
);
alter table public.poll_votes enable row level security;
drop policy if exists "read poll votes" on public.poll_votes;
drop policy if exists "members vote in polls" on public.poll_votes;
drop policy if exists "own poll votes remove" on public.poll_votes;
create policy "read poll votes" on public.poll_votes for select to authenticated using (public.can_read_base(base_id));
create policy "members vote in polls" on public.poll_votes for insert to authenticated with check (user_id = auth.uid() and public.is_member(base_id));
create policy "own poll votes remove" on public.poll_votes for delete to authenticated using (user_id = auth.uid());
grant select, insert, delete on public.poll_votes to authenticated;

-- 10. Moderation (owner, 9 Dec 2026): people edit or delete their own threads and comments; a base owner makes members admins;
--     the owner and admins delete any thread or comment, remove members and ban them (a banned person can't rejoin).
alter table public.base_members add column if not exists role text not null default 'member' check (role in ('member', 'admin'));
alter table public.base_threads add column if not exists edited_at timestamptz;
alter table public.thread_comments add column if not exists edited_at timestamptz;
create table if not exists public.base_bans (
  base_id text not null references public.bases on delete cascade,
  user_id uuid not null references auth.users on delete cascade,
  code text not null default '',
  by_id uuid not null default auth.uid() references auth.users on delete cascade,
  at timestamptz not null default now(),
  primary key (base_id, user_id)
);
create or replace function public.is_owner(b text) returns boolean language sql stable security definer set search_path = public as
$$ select exists (select 1 from bases where id = b and created_by = auth.uid()) $$;
create or replace function public.is_mod(b text) returns boolean language sql stable security definer set search_path = public as
$$ select public.is_owner(b) or exists (select 1 from base_members where base_id = b and user_id = auth.uid() and role = 'admin') $$;
create or replace function public.is_banned(b text, u uuid) returns boolean language sql stable security definer set search_path = public as
$$ select exists (select 1 from base_bans where base_id = b and user_id = u) $$;
grant execute on function public.is_owner(text), public.is_mod(text), public.is_banned(text, uuid) to authenticated;
drop policy if exists "own threads remove" on public.base_threads;
drop policy if exists "remove threads" on public.base_threads;
drop policy if exists "edit own threads" on public.base_threads;
create policy "remove threads" on public.base_threads for delete to authenticated using (user_id = auth.uid() or public.is_mod(base_id));
create policy "edit own threads" on public.base_threads for update to authenticated using (user_id = auth.uid()) with check (user_id = auth.uid());
drop policy if exists "own comments remove" on public.thread_comments;
drop policy if exists "remove comments" on public.thread_comments;
drop policy if exists "edit own comments" on public.thread_comments;
create policy "remove comments" on public.thread_comments for delete to authenticated using (user_id = auth.uid() or public.is_mod(base_id));
create policy "edit own comments" on public.thread_comments for update to authenticated using (user_id = auth.uid()) with check (user_id = auth.uid());
grant update on public.base_threads, public.thread_comments to authenticated;
drop policy if exists "owner sets roles" on public.base_members;
create policy "owner sets roles" on public.base_members for update to authenticated using (public.is_owner(base_id)) with check (public.is_owner(base_id));
grant update on public.base_members to authenticated;
drop policy if exists "leave" on public.base_members;
drop policy if exists "leave or removed" on public.base_members;
create policy "leave or removed" on public.base_members for delete to authenticated using (user_id = auth.uid()
  or (public.is_mod(base_id) and not exists (select 1 from public.bases b where b.id = base_id and b.created_by = user_id) and (role <> 'admin' or public.is_owner(base_id))));
drop policy if exists "join public" on public.base_members;
create policy "join public" on public.base_members for insert to authenticated with check (user_id = auth.uid() and not public.is_banned(base_id, auth.uid())
  and exists (select 1 from public.bases b where b.id = base_id and (b.visibility = 'public' or b.created_by = auth.uid())));
alter table public.base_bans enable row level security;
drop policy if exists "mods see bans" on public.base_bans;
drop policy if exists "mods ban" on public.base_bans;
drop policy if exists "mods unban" on public.base_bans;
create policy "mods see bans" on public.base_bans for select to authenticated using (public.is_mod(base_id) or user_id = auth.uid());
create policy "mods ban" on public.base_bans for insert to authenticated with check (public.is_mod(base_id) and by_id = auth.uid()
  and not exists (select 1 from public.bases b where b.id = base_id and b.created_by = user_id));
create policy "mods unban" on public.base_bans for delete to authenticated using (public.is_mod(base_id));
grant select, insert, delete on public.base_bans to authenticated;
create or replace function public.join_with_key(k text) returns text language plpgsql security definer set search_path = public as $$
declare b text; c text;
begin
  if auth.uid() is null then return null; end if;
  select base_id into b from base_keys where upper(regexp_replace(key, '[^A-Za-z0-9]', '', 'g')) = upper(regexp_replace(k, '[^A-Za-z0-9]', '', 'g'));
  if b is null then return null; end if;
  if exists (select 1 from base_bans where base_id = b and user_id = auth.uid()) then return null; end if;   -- banned: the key doesn't work
  select code into c from people where user_id = auth.uid();
  insert into base_members (base_id, user_id, code) values (b, auth.uid(), coalesce(c, '')) on conflict do nothing;
  return b;
end $$;
notify pgrst, 'reload schema';

-- 11. Photos in threads and comments (owner, 10 Dec 2026 12:30). Photos are shrunk on the phone (1280 px, JPEG ~0.72) and stored in the gallery bucket
-- under the poster's own folder; a thread holds up to 4 photo links, a comment up to 2, and only links to our own gallery are allowed.
alter table public.base_threads add column if not exists pics jsonb not null default '[]'::jsonb;
alter table public.thread_comments add column if not exists pics jsonb not null default '[]'::jsonb;
alter table public.base_threads drop constraint if exists base_threads_pics_ok;
alter table public.base_threads add constraint base_threads_pics_ok check (jsonb_typeof(pics) = 'array' and jsonb_array_length(pics) <= 4 and not jsonb_path_exists(pics, '$[*] ? (!(@ like_regex "^https://[a-z0-9]+\\.supabase\\.co/storage/v1/object/public/gallery/"))'));
alter table public.thread_comments drop constraint if exists thread_comments_pics_ok;
alter table public.thread_comments add constraint thread_comments_pics_ok check (jsonb_typeof(pics) = 'array' and jsonb_array_length(pics) <= 2 and not jsonb_path_exists(pics, '$[*] ? (!(@ like_regex "^https://[a-z0-9]+\\.supabase\\.co/storage/v1/object/public/gallery/"))'));
notify pgrst, 'reload schema';

-- 12. Redeem codes (owner, 10 Dec 2026 16:54): codes he gives creators unlock a plan (e.g. Unlimited) for some days.
-- Codes are hidden from users (no select policy); the app can only try one with redeem_code(), which checks it on the server.
create table if not exists public.promo_codes (
  code text primary key check (code ~ '^[A-Z0-9-]{4,32}$'),
  plan text not null check (plan in ('plus', 'unlimited')),
  days int not null default 30 check (days between 1 and 3650),
  max_uses int not null default 1 check (max_uses between 1 and 100000),
  note text not null default '',
  active boolean not null default true,
  created_at timestamptz not null default now()
);
create table if not exists public.code_redemptions (
  code text not null references public.promo_codes(code) on delete cascade,
  user_id uuid not null references auth.users(id) on delete cascade,
  plan text not null,
  until timestamptz not null,
  redeemed_at timestamptz not null default now(),
  primary key (code, user_id)
);
alter table public.promo_codes enable row level security;
alter table public.code_redemptions enable row level security;
drop policy if exists "own redemptions" on public.code_redemptions;
create policy "own redemptions" on public.code_redemptions for select using (user_id = auth.uid());

create or replace function public.redeem_code(p_code text) returns json language plpgsql security definer set search_path = public as $$
declare c public.promo_codes; n int; u timestamptz; k text := regexp_replace(upper(coalesce(p_code, '')), '[^A-Z0-9-]', '', 'g');
begin
  if auth.uid() is null then raise exception 'Sign in first to redeem a code'; end if;
  select * into c from public.promo_codes where code = k and active for update;
  if not found then raise exception 'That code isn''t valid'; end if;
  if exists (select 1 from public.code_redemptions where code = k and user_id = auth.uid()) then raise exception 'You''ve already used this code'; end if;
  select count(*) into n from public.code_redemptions where code = k;
  if n >= c.max_uses then raise exception 'This code has been used up'; end if;
  u := now() + make_interval(days => c.days);
  insert into public.code_redemptions (code, user_id, plan, until) values (k, auth.uid(), c.plan, u);
  return json_build_object('plan', c.plan, 'until', u);
end $$;
create or replace function public.my_plan() returns json language sql stable security definer set search_path = public as $$
  select json_build_object('plan', plan, 'until', until) from public.code_redemptions
  where user_id = auth.uid() and until > now() order by (plan = 'unlimited') desc, until desc limit 1;
$$;
revoke all on function public.redeem_code(text) from public, anon; grant execute on function public.redeem_code(text) to authenticated;
revoke all on function public.my_plan() from public, anon; grant execute on function public.my_plan() to authenticated;
notify pgrst, 'reload schema';

-- 13. Report and delete account (owner, 11 Dec 2026: Apple needs both before review)
create table if not exists public.reports (
  id bigint generated always as identity primary key,
  by_id uuid default auth.uid() references auth.users on delete set null,
  kind text not null check (kind in ('thread','comment','person')),
  target text not null,
  about_code text,
  reason text not null,
  excerpt text,
  at timestamptz not null default now(),
  done boolean not null default false
);
alter table public.reports enable row level security;
drop policy if exists "anyone signed in can report" on public.reports;
create policy "anyone signed in can report" on public.reports for insert to authenticated with check (by_id = auth.uid());
-- nobody reads reports through the app; the owner reads them in the Supabase dashboard (Table editor › reports)

create or replace function public.delete_my_account() returns void
language plpgsql security definer set search_path = public, auth, storage as $$
declare u uuid := auth.uid();
begin
  if u is null then raise exception 'signed out'; end if;
  begin   -- photos: newer Supabase may refuse deleting files from SQL; then they're cleared by hand from the dashboard within 30 days
    delete from storage.objects where bucket_id in ('gallery', 'slabs') and (storage.foldername(name))[1] = u::text;
  exception when others then null; end;
  delete from auth.users where id = u;   -- every table above is "on delete cascade", so their rows go too
end $$;
revoke all on function public.delete_my_account() from public, anon;
grant execute on function public.delete_my_account() to authenticated;

-- 14. Community filter and app-wide bans (owner, 11 Dec 2026: "a filter when people are being nasty: racism, sexism ... we can ban them").
-- The app checks posts before sending (modfilter.js); this is the same check on the server, so a changed app can't get around it.
-- Each word's pattern lets every letter repeat (n+i+g+g+e+r+), so stretched spellings are caught but shorter real words (Niger, con) aren't.
create table if not exists public.banned_words (w text primary key, p text not null);
insert into public.banned_words (w, p) values
  ('nigger', '(^| )n+i+g+g+e+r+( |$)'),
  ('nigga', '(^| )n+i+g+g+a+( |$)'),
  ('niggah', '(^| )n+i+g+g+a+h+( |$)'),
  ('nigguh', '(^| )n+i+g+g+u+h+( |$)'),
  ('chink', '(^| )c+h+i+n+k+( |$)'),
  ('chinky', '(^| )c+h+i+n+k+y+( |$)'),
  ('gook', '(^| )g+o+o+k+( |$)'),
  ('spic', '(^| )s+p+i+c+( |$)'),
  ('spick', '(^| )s+p+i+c+k+( |$)'),
  ('wetback', '(^| )w+e+t+b+a+c+k+( |$)'),
  ('beaner', '(^| )b+e+a+n+e+r+( |$)'),
  ('kike', '(^| )k+i+k+e+( |$)'),
  ('kyke', '(^| )k+y+k+e+( |$)'),
  ('paki', '(^| )p+a+k+i+( |$)'),
  ('raghead', '(^| )r+a+g+h+e+a+d+( |$)'),
  ('towelhead', '(^| )t+o+w+e+l+h+e+a+d+( |$)'),
  ('sandnigger', '(^| )s+a+n+d+n+i+g+g+e+r+( |$)'),
  ('jigaboo', '(^| )j+i+g+a+b+o+o+( |$)'),
  ('porchmonkey', '(^| )p+o+r+c+h+m+o+n+k+e+y+( |$)'),
  ('junglebunny', '(^| )j+u+n+g+l+e+b+u+n+n+y+( |$)'),
  ('zipperhead', '(^| )z+i+p+p+e+r+h+e+a+d+( |$)'),
  ('slanteye', '(^| )s+l+a+n+t+e+y+e+( |$)'),
  ('golliwog', '(^| )g+o+l+l+i+w+o+g+( |$)'),
  ('wog', '(^| )w+o+g+( |$)'),
  ('darkie', '(^| )d+a+r+k+i+e+( |$)'),
  ('sambo', '(^| )s+a+m+b+o+( |$)'),
  ('pickaninny', '(^| )p+i+c+k+a+n+i+n+n+y+( |$)'),
  ('redskin', '(^| )r+e+d+s+k+i+n+( |$)'),
  ('injun', '(^| )i+n+j+u+n+( |$)'),
  ('gyppo', '(^| )g+y+p+p+o+( |$)'),
  ('chingchong', '(^| )c+h+i+n+g+c+h+o+n+g+( |$)'),
  ('keling', '(^| )k+e+l+i+n+g+( |$)'),
  ('ching chong', '(^| )c+h+i+n+g+ +c+h+o+n+g+( |$)'),
  ('faggot', '(^| )f+a+g+g+o+t+( |$)'),
  ('fag', '(^| )f+a+g+( |$)'),
  ('fagot', '(^| )f+a+g+o+t+( |$)'),
  ('dyke', '(^| )d+y+k+e+( |$)'),
  ('tranny', '(^| )t+r+a+n+n+y+( |$)'),
  ('shemale', '(^| )s+h+e+m+a+l+e+( |$)'),
  ('trannie', '(^| )t+r+a+n+n+i+e+( |$)'),
  ('poofter', '(^| )p+o+o+f+t+e+r+( |$)'),
  ('batty boy', '(^| )b+a+t+t+y+ +b+o+y+( |$)'),
  ('battyboy', '(^| )b+a+t+t+y+b+o+y+( |$)'),
  ('cunt', '(^| )c+u+n+t+( |$)'),
  ('whore', '(^| )w+h+o+r+e+( |$)'),
  ('slut', '(^| )s+l+u+t+( |$)'),
  ('skank', '(^| )s+k+a+n+k+( |$)'),
  ('make me a sandwich', '(^| )m+a+k+e+ +m+e+ +a+ +s+a+n+d+w+i+c+h+( |$)'),
  ('get back in the kitchen', '(^| )g+e+t+ +b+a+c+k+ +i+n+ +t+h+e+ +k+i+t+c+h+e+n+( |$)'),
  ('send nudes', '(^| )s+e+n+d+ +n+u+d+e+s+( |$)'),
  ('rape you', '(^| )r+a+p+e+ +y+o+u+( |$)'),
  ('i will rape', '(^| )i+ +w+i+l+l+ +r+a+p+e+( |$)'),
  ('retard', '(^| )r+e+t+a+r+d+( |$)'),
  ('retarded', '(^| )r+e+t+a+r+d+e+d+( |$)'),
  ('spastic', '(^| )s+p+a+s+t+i+c+( |$)'),
  ('spaz', '(^| )s+p+a+z+( |$)'),
  ('mongoloid', '(^| )m+o+n+g+o+l+o+i+d+( |$)'),
  ('heil hitler', '(^| )h+e+i+l+ +h+i+t+l+e+r+( |$)'),
  ('sieg heil', '(^| )s+i+e+g+ +h+e+i+l+( |$)'),
  ('white power', '(^| )w+h+i+t+e+ +p+o+w+e+r+( |$)'),
  ('gas the jews', '(^| )g+a+s+ +t+h+e+ +j+e+w+s+( |$)'),
  ('kill yourself', '(^| )k+i+l+l+ +y+o+u+r+s+e+l+f+( |$)'),
  ('kys', '(^| )k+y+s+( |$)'),
  ('go die', '(^| )g+o+ +d+i+e+( |$)'),
  ('hope you die', '(^| )h+o+p+e+ +y+o+u+ +d+i+e+( |$)'),
  ('i will kill you', '(^| )i+ +w+i+l+l+ +k+i+l+l+ +y+o+u+( |$)'),
  ('neck yourself', '(^| )n+e+c+k+ +y+o+u+r+s+e+l+f+( |$)'),
  ('hang yourself', '(^| )h+a+n+g+ +y+o+u+r+s+e+l+f+( |$)')
on conflict (w) do update set p = excluded.p;
alter table public.banned_words enable row level security;   -- no policies: nobody reads or changes the list through the app

-- People banned from all of Code Base. The owner bans someone in the Supabase dashboard (Table editor › app_bans › insert their user_id,
-- found in the people table by their Code Name), usually after reading the reports table.
-- A banned person can still open their own vault, but can't post, chat, message, or change their profile or bases.
create table if not exists public.app_bans (
  user_id uuid primary key references auth.users on delete cascade,
  reason text not null default '',
  at timestamptz not null default now()
);
alter table public.app_bans enable row level security;
drop policy if exists "see your own ban" on public.app_bans;
create policy "see your own ban" on public.app_bans for select to authenticated using (user_id = auth.uid());
grant select on public.app_bans to authenticated;

-- lower case, l33t letters undone, dots inside words dropped, letters only; then single letters spaced out ("f a g") joined up
create or replace function public.cv_clean(t text) returns text language sql immutable as $$
  select btrim(regexp_replace(regexp_replace(translate(lower(coalesce(t, '')), '01345789@$', 'oieastbgas'), '([a-z])[.*_~-]+(?=[a-z])', '\1', 'g'), '[^a-z]+', ' ', 'g'))
$$;

create or replace function public.cv_check_post() returns trigger language plpgsql security definer set search_path = public as $$
declare j jsonb := to_jsonb(new); s text;
begin
  if exists (select 1 from public.app_bans b where b.user_id = auth.uid()) then
    raise exception 'CV_BANNED: this account is banned from posting' using errcode = '42501';
  end if;
  s := public.cv_clean(concat_ws(' ', j->>'text', j->>'title', j->>'body', j->>'bio', j->>'name', j->>'about', j->>'code', j->>'place'));
  if exists (select 1 from public.banned_words b where s ~ b.p or regexp_replace(s, ' (?=[a-z]( |$))', '', 'g') ~ b.p) then
    raise exception 'CV_ABUSE: that breaks the community rules' using errcode = '23514';
  end if;
  return new;
end $$;

do $$ declare t text; begin
  foreach t in array array['base_messages', 'base_threads', 'thread_comments', 'dms', 'people', 'bases', 'posts'] loop
    execute format('drop trigger if exists cv_check_post on public.%I', t);
    execute format('create trigger cv_check_post before insert or update on public.%I for each row execute function public.cv_check_post()', t);
  end loop;
end $$;

-- 15. Creator plan (owner, 11 Dec 2026 20:02: "Creator version with all unlimited, redeemable by code"; 20:03: "owner version is not needed anymore").
-- A Creator code unlocks everything Unlimited has, plus the Creator badge, checked on the server like every other code.
alter table public.promo_codes drop constraint if exists promo_codes_plan_check;
alter table public.promo_codes add constraint promo_codes_plan_check check (plan in ('plus', 'unlimited', 'creator'));
create or replace function public.my_plan() returns json language sql stable security definer set search_path = public as $$
  select json_build_object('plan', plan, 'until', until) from public.code_redemptions
  where user_id = auth.uid() and until > now() order by (plan = 'creator') desc, (plan = 'unlimited') desc, until desc limit 1;
$$;
revoke all on function public.my_plan() from public, anon; grant execute on function public.my_plan() to authenticated;
-- the owner's own Creator code was added by hand in the SQL editor (codes never go in this public file)
notify pgrst, 'reload schema';

-- ===== 16. (11 Dec 2026) "Who can message you" defaults to everyone; Creator for the owner's Code Name =====
alter table public.people alter column dm set default 'everyone';
-- Grant Creator by Code Name (owner runs this; swap the code name for each creator):
-- insert into public.code_redemptions (code, user_id, plan, until)
--   select '<CODE>', user_id, 'creator', now() + interval '3650 days' from public.people where code = '<codename>' on conflict do nothing;
-- 17. (12 Dec 2026) Give Creator by the person's Google EMAIL, not their Code Name (a Code Name can belong to an older account id):
-- insert into public.code_redemptions (code, user_id, plan, until)
--   select '<CODE>', id, 'creator', now() + interval '3650 days' from auth.users where email = '<their google email>' on conflict do nothing;

-- ===== 18. (12 Dec 2026) iPhone subscriptions and referrals =====
-- Owner, 12 Dec 14:00: everyone gets a personal referral code (their Code Name). When a friend who joined with it
-- starts their first PAID month (after the free trial), the referrer gets one month free of their OWN plan (owner 14:09),
-- as a one-time Apple offer code (the owner makes these in App Store Connect and pastes them in below).
-- Purchases are written only by the store worker (worker/store.js) after it asks Apple itself.

create table if not exists public.store_subs (
  user_id uuid primary key references auth.users(id) on delete cascade,
  tier text not null check (tier in ('plus','unlimited')),
  expires_at timestamptz not null,
  first_paid_at timestamptz,
  original_tx text unique,
  sandbox boolean not null default false,
  updated_at timestamptz not null default now()
);
alter table public.store_subs enable row level security;
drop policy if exists "see my store plan" on public.store_subs;
create policy "see my store plan" on public.store_subs for select using (user_id = auth.uid());

create table if not exists public.referrals (
  friend_id uuid primary key default auth.uid() references auth.users(id) on delete cascade,
  referrer_code text not null,
  at timestamptz not null default now()
);
alter table public.referrals enable row level security;
drop policy if exists "add my own referral once" on public.referrals;
create policy "add my own referral once" on public.referrals for insert to authenticated
  with check (friend_id = auth.uid() and lower(referrer_code) <> lower(coalesce((select code from public.people where user_id = auth.uid()), '')));
drop policy if exists "see my referral" on public.referrals;
create policy "see my referral" on public.referrals for select using (friend_id = auth.uid());

create table if not exists public.offer_codes (
  code text primary key,
  tier text not null check (tier in ('plus','unlimited')),
  given_to uuid references auth.users(id) on delete set null,
  for_friend uuid unique,
  given_at timestamptz
);
alter table public.offer_codes enable row level security;
drop policy if exists "see my reward codes" on public.offer_codes;
create policy "see my reward codes" on public.offer_codes for select using (given_to = auth.uid());

-- how many friends you've brought in, and how many have subscribed (for the Invite page)
create or replace function public.my_referrals() returns json language sql stable security definer set search_path = public as $$
  select json_build_object(
    'joined', (select count(*) from referrals r join people p on lower(p.code) = lower(r.referrer_code) where p.user_id = auth.uid()),
    'rewards', coalesce((select json_agg(json_build_object('code', code, 'tier', tier, 'at', given_at) order by given_at desc) from offer_codes where given_to = auth.uid()), '[]'::json));
$$;
revoke all on function public.my_referrals() from public, anon; grant execute on function public.my_referrals() to authenticated;

-- the store worker saves a purchase; the first paid month is kept, never moved later
create or replace function public.store_sub_upsert(r json) returns void language plpgsql security definer set search_path = public as $$
begin
  insert into store_subs (user_id, tier, expires_at, first_paid_at, original_tx, sandbox, updated_at)
  values ((r->>'user_id')::uuid, r->>'tier', (r->>'expires_at')::timestamptz, (r->>'first_paid_at')::timestamptz, r->>'original_tx', coalesce((r->>'sandbox')::boolean, false), now())
  on conflict (user_id) do update set tier = excluded.tier, expires_at = excluded.expires_at, original_tx = excluded.original_tx,
    sandbox = excluded.sandbox, updated_at = now(), first_paid_at = coalesce(store_subs.first_paid_at, excluded.first_paid_at);
end $$;
revoke all on function public.store_sub_upsert(json) from public, anon, authenticated;   -- only the worker's service key

-- the reward: once per friend, only for a real (not sandbox) first paid month, never to yourself
create or replace function public.give_referral_reward() returns trigger language plpgsql security definer set search_path = public as $$
declare ref_uid uuid; c text; want text;
begin
  if new.first_paid_at is null or new.sandbox or (tg_op = 'UPDATE' and old.first_paid_at is not null) then return new; end if;
  select p.user_id into ref_uid from referrals r join people p on lower(p.code) = lower(r.referrer_code) where r.friend_id = new.user_id;
  if ref_uid is null or ref_uid = new.user_id or exists (select 1 from offer_codes where for_friend = new.user_id) then return new; end if;
  -- owner, 12 Dec 14:09 (the generous rule): a free month of the INVITER'S OWN plan; an inviter on Free gets a month of what the friend bought
  select tier into want from store_subs where user_id = ref_uid and expires_at > now();
  want := coalesce(want, new.tier);
  select code into c from offer_codes where tier = want and given_to is null limit 1 for update skip locked;
  if c is null then return new; end if;   -- out of codes: nothing is given; keep the pool topped up (see the bottom of this section)
  update offer_codes set given_to = ref_uid, for_friend = new.user_id, given_at = now() where code = c;
  return new;
end $$;
drop trigger if exists store_subs_reward on public.store_subs;
create trigger store_subs_reward after insert or update of first_paid_at on public.store_subs for each row execute function public.give_referral_reward();

-- my_plan: Creator / promo codes as before, plus an active App Store subscription
create or replace function public.my_plan() returns json language sql stable security definer set search_path = public as $$
  select json_build_object('plan', plan, 'until', until) from (
    select plan, until from public.code_redemptions where user_id = auth.uid() and until > now()
    union all
    select tier, expires_at from public.store_subs where user_id = auth.uid() and expires_at > now()
  ) x order by (plan = 'creator') desc, (plan = 'unlimited') desc, until desc limit 1;
$$;
revoke all on function public.my_plan() from public, anon; grant execute on function public.my_plan() to authenticated;
notify pgrst, 'reload schema';
-- Load Apple offer codes (owner: download each batch's CSV from App Store Connect, then one line per code; never put codes in this public file):
-- insert into public.offer_codes (code, tier) values ('<CODE>', 'unlimited'), ('<CODE>', 'plus') on conflict do nothing;

-- ===== 19. (12 Dec 2026) Privacy sweep: a private vault's slabs and photos only reach its owner and their crew =====
-- Owner, 12 Dec 19:40: "can we make sure that no errors left?". Before this, any signed-in member could read every person's
-- slab pictures (people.thumbs / people.showcase) and every gallery photo, even from private vaults, straight from the server.
create or replace function public.can_see_vault(p uuid) returns boolean language sql stable security definer set search_path = public as $$
  select p = auth.uid()
    or exists (select 1 from people where user_id = p and visibility = 'public')
    or (exists (select 1 from follows where follower = auth.uid() and followee = p)
        and exists (select 1 from follows where follower = p and followee = auth.uid()));   -- your crew: you follow each other
$$;
revoke select on public.people from anon, authenticated;
grant select (user_id, code, pic, bio, ig, dm, allows, visibility, slabs, updated_at) on public.people to authenticated;
create or replace function public.vault_thumbs() returns table (user_id uuid, thumbs text[]) language sql stable security definer set search_path = public as $$
  select user_id, thumbs from people where public.can_see_vault(user_id);
$$;
create or replace function public.vault_of(p uuid) returns jsonb language sql stable security definer set search_path = public as $$
  select case when public.can_see_vault(p) then showcase else '[]'::jsonb end from people where user_id = p;
$$;
revoke all on function public.can_see_vault(uuid) from public; grant execute on function public.can_see_vault(uuid) to anon, authenticated;   -- signed-out visitors: public vaults only
revoke all on function public.vault_thumbs() from public, anon; grant execute on function public.vault_thumbs() to authenticated;
revoke all on function public.vault_of(uuid) from public, anon; grant execute on function public.vault_of(uuid) to authenticated;
drop policy if exists "posts are public" on public.posts;
drop policy if exists "posts you may see" on public.posts;
create policy "posts you may see" on public.posts for select using (public.can_see_vault(user_id));
notify pgrst, 'reload schema';

-- ===== 20. (15 Dec 2026) Notifications: each phone's notification address (owner OK 01:08) =====
-- The app saves it after the person says yes to notifications. Only the person can add or see their own; the sender
-- (a Cloudflare worker with the service key) reads them to send.
create table if not exists public.push_tokens (
  token text primary key,
  user_id uuid not null references auth.users(id) on delete cascade,
  platform text not null default 'ios' check (platform in ('ios', 'android')),
  updated_at timestamptz not null default now()
);
alter table public.push_tokens enable row level security;
drop policy if exists "own push tokens" on public.push_tokens;
create policy "own push tokens" on public.push_tokens for all to authenticated using (user_id = auth.uid()) with check (user_id = auth.uid());
grant select, insert, update, delete on public.push_tokens to authenticated;
notify pgrst, 'reload schema';

-- ===== 21. (16 Dec 2026) Show each member's plan on their profile (owner 02:10: "I can't see my friends vault or the plan they're in") =====
-- Only the plan's name (creator, unlimited, plus) is shared, never codes, dates or payments. Free shows nothing.
create or replace function public.plans_of(codes text[]) returns table (code text, plan text) language sql stable security definer set search_path = public as $$
  select p.code, (select x.plan from (
      select r.plan from public.code_redemptions r where r.user_id = p.user_id and r.until > now()
      union all select s.tier from public.store_subs s where s.user_id = p.user_id and s.expires_at > now()
    ) x order by (x.plan = 'creator') desc, (x.plan = 'unlimited') desc limit 1) as plan
  from public.people p where p.code = any(codes[1:200]);
$$;
revoke all on function public.plans_of(text[]) from public, anon; grant execute on function public.plans_of(text[]) to authenticated;
notify pgrst, 'reload schema';

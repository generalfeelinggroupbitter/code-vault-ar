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

-- Code Vault: accounts that follow you to any device.
-- Paste all of this into Supabase → SQL Editor → New query, then click Run. Safe to run again.

-- 1. Profiles: your Code Name, look, crew, bases and settings
create table if not exists public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  code text unique,
  data jsonb not null default '{}'::jsonb,
  updated_at timestamptz not null default now()
);
alter table public.profiles enable row level security;
drop policy if exists "own profile read" on public.profiles;
drop policy if exists "own profile write" on public.profiles;
drop policy if exists "own profile update" on public.profiles;
create policy "own profile read"   on public.profiles for select using (auth.uid() = id);
create policy "own profile write"  on public.profiles for insert with check (auth.uid() = id);
create policy "own profile update" on public.profiles for update using (auth.uid() = id) with check (auth.uid() = id);

-- 2. Slabs: each slab in your vault (details here, photos in storage)
create table if not exists public.slabs (
  user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  id text not null,
  data jsonb not null default '{}'::jsonb,
  deleted boolean not null default false,
  updated_at timestamptz not null default now(),
  primary key (user_id, id)
);
alter table public.slabs enable row level security;
drop policy if exists "own slabs read" on public.slabs;
drop policy if exists "own slabs write" on public.slabs;
drop policy if exists "own slabs update" on public.slabs;
create policy "own slabs read"   on public.slabs for select using (auth.uid() = user_id);
create policy "own slabs write"  on public.slabs for insert with check (auth.uid() = user_id);
create policy "own slabs update" on public.slabs for update using (auth.uid() = user_id) with check (auth.uid() = user_id);

-- 3. Slab photos: a private folder per person
insert into storage.buckets (id, name, public) values ('slabs', 'slabs', false) on conflict (id) do nothing;
drop policy if exists "own slab photos read" on storage.objects;
drop policy if exists "own slab photos add" on storage.objects;
drop policy if exists "own slab photos change" on storage.objects;
create policy "own slab photos read"   on storage.objects for select using (bucket_id = 'slabs' and (storage.foldername(name))[1] = auth.uid()::text);
create policy "own slab photos add"    on storage.objects for insert with check (bucket_id = 'slabs' and (storage.foldername(name))[1] = auth.uid()::text);
create policy "own slab photos change" on storage.objects for update using (bucket_id = 'slabs' and (storage.foldername(name))[1] = auth.uid()::text);

-- 4. Let signed-in people use the tables (the rules above still limit each person to their own rows)
grant select, insert, update on public.profiles to authenticated;
grant select, insert, update on public.slabs to authenticated;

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

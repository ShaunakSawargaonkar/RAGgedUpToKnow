-- ============================================================
-- Run this once in your Supabase SQL Editor to set up schema.
-- ============================================================

create table public.documents (
    id           uuid        primary key default gen_random_uuid(),
    user_id      uuid        not null references auth.users (id) on delete cascade,
    filename     text        not null,
    storage_path text        not null,
    chunk_count  int         not null,
    created_at   timestamptz not null default now()
);

-- Enforce row-level isolation: users only see their own documents.
alter table public.documents enable row level security;

create policy "users_manage_own_documents"
    on public.documents
    for all
    using (auth.uid() = user_id);

-- ============================================================
-- Storage: create a private bucket named "documents" via the
-- Supabase Dashboard (Storage > New bucket > name: documents,
-- toggle Public off).
-- ============================================================

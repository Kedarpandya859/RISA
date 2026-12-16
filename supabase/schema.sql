-- Shared store for the team's edits in the Sponsor Growth Center.
-- One row per document; "col" is the collection (tasks, opp_events, ...).
create table if not exists public.risa_gc_docs (
  col text not null,
  id text not null,
  doc jsonb not null,
  updated_at timestamptz not null default now(),
  primary key (col, id),
  constraint risa_gc_docs_col_ok check (col in ('tasks','opp_events','new_opps','qual_events','campaign_edits','payments','settings','bet_edits','log')),
  constraint risa_gc_docs_size_ok check (octet_length(doc::text) < 20000)
);

alter table public.risa_gc_docs enable row level security;

-- Demo app with no login: anyone using the app may read and edit this table only.
drop policy if exists risa_gc_read on public.risa_gc_docs;
drop policy if exists risa_gc_insert on public.risa_gc_docs;
drop policy if exists risa_gc_update on public.risa_gc_docs;
drop policy if exists risa_gc_delete on public.risa_gc_docs;
create policy risa_gc_read on public.risa_gc_docs for select to anon, authenticated using (true);
create policy risa_gc_insert on public.risa_gc_docs for insert to anon, authenticated with check (true);
create policy risa_gc_update on public.risa_gc_docs for update to anon, authenticated using (true) with check (true);
create policy risa_gc_delete on public.risa_gc_docs for delete to anon, authenticated using (true);

grant select, insert, update, delete on public.risa_gc_docs to anon, authenticated;

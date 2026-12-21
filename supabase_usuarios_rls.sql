-- v114: RLS para la tabla de sincronización `usuarios`. Ejecutar en Supabase → SQL Editor.
alter table public.usuarios enable row level security;
drop policy if exists usuarios_select on public.usuarios;
drop policy if exists usuarios_insert on public.usuarios;
drop policy if exists usuarios_update on public.usuarios;
drop policy if exists usuarios_delete on public.usuarios;
create policy usuarios_select on public.usuarios for select to authenticated using (auth.uid() = id);
create policy usuarios_insert on public.usuarios for insert to authenticated with check (auth.uid() = id);
create policy usuarios_update on public.usuarios for update to authenticated using (auth.uid() = id) with check (auth.uid() = id);
create policy usuarios_delete on public.usuarios for delete to authenticated using (auth.uid() = id);

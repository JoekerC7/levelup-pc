create table if not exists public.integrantes (
    id bigint generated always as identity primary key,
    nome text not null,
    cargo text not null,
    biografia text not null,
    foto_url text
);

alter table public.integrantes enable row level security;

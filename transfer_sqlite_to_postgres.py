"""
transfer_sqlite_to_postgres.py
──────────────────────────────
Migra todos os dados do SQLite (instance/stevedore.db) para o PostgreSQL.

Uso:
    # 1. Garantir que o .env tem o DATABASE_URL a apontar para o PostgreSQL
    # 2. Correr este script:
    python transfer_sqlite_to_postgres.py

O script:
  - Lê todos os dados do SQLite
  - Liga-se ao PostgreSQL (via DATABASE_URL do .env)
  - Cria todas as tabelas no PostgreSQL
  - Insere os dados na ordem correcta (respeitando foreign keys)
  - Corrige as sequences de auto-increment no PostgreSQL
"""

import os
import sys
import sqlite3
from dotenv import load_dotenv

load_dotenv()

SQLITE_PATH = os.path.join(os.path.dirname(__file__), 'instance', 'stevedore.db')
PG_URL = os.environ.get('DATABASE_URL', '')

if not PG_URL or 'postgresql' not in PG_URL:
    print('ERRO: DATABASE_URL não está configurado para PostgreSQL no .env')
    print('  Exemplo: DATABASE_URL=postgresql://micd_user:password@localhost:5432/micd')
    sys.exit(1)

if not os.path.exists(SQLITE_PATH):
    print(f'ERRO: Ficheiro SQLite não encontrado em {SQLITE_PATH}')
    sys.exit(1)

# Patch URL prefix if needed
if PG_URL.startswith('postgres://'):
    PG_URL = PG_URL.replace('postgres://', 'postgresql://', 1)

print(f'SQLite  : {SQLITE_PATH}')
print(f'Postgres: {PG_URL[:PG_URL.index("@")+1]}***')
print()

# ── 1. Criar schema no PostgreSQL via Flask app ───────────────────────────────
print('[1/4] A criar schema no PostgreSQL...')
os.environ['DATABASE_URL'] = PG_URL
from app import create_app, db as pg_db

app = create_app()
with app.app_context():
    pg_db.create_all()
print('      Schema criado.')

# ── 2. Ler dados do SQLite ────────────────────────────────────────────────────
print('[2/4] A ler dados do SQLite...')

# Tabelas na ordem correcta (dependências primeiro)
TABLES = [
    'departments',
    'divisions',
    'operator_types',
    'shifts',
    'esteva_companies',
    'users',
    'permissions',
    'requisitions',
    'requisition_items',
    'requisition_item_staff',
    'requisition_allocations',
    'staff_members',
    'audit_logs',
]

sq_conn = sqlite3.connect(SQLITE_PATH)
sq_conn.row_factory = sqlite3.Row
sq_cur = sq_conn.cursor()

table_data = {}
for table in TABLES:
    try:
        sq_cur.execute(f'SELECT * FROM {table}')
        rows = sq_cur.fetchall()
        table_data[table] = [dict(r) for r in rows]
        print(f'      {table}: {len(table_data[table])} registos')
    except sqlite3.OperationalError:
        table_data[table] = []
        print(f'      {table}: tabela não encontrada no SQLite (ignorada)')

sq_conn.close()

# ── 3. Inserir dados no PostgreSQL ───────────────────────────────────────────
print('[3/4] A inserir dados no PostgreSQL...')

import psycopg2
import psycopg2.extras

pg_conn = psycopg2.connect(PG_URL)
pg_conn.autocommit = False
pg_cur = pg_conn.cursor()

# Desactivar temporarily foreign key checks via deferred constraints
pg_cur.execute('SET CONSTRAINTS ALL DEFERRED;')

for table in TABLES:
    rows = table_data.get(table, [])
    if not rows:
        continue

    cols = list(rows[0].keys())
    col_str = ', '.join(f'"{c}"' for c in cols)
    placeholders = ', '.join(['%s'] * len(cols))
    insert_sql = f'INSERT INTO {table} ({col_str}) VALUES ({placeholders}) ON CONFLICT DO NOTHING'

    values = [tuple(r[c] for c in cols) for r in rows]
    try:
        psycopg2.extras.execute_batch(pg_cur, insert_sql, values, page_size=500)
        print(f'      {table}: {len(values)} registos inseridos')
    except Exception as e:
        pg_conn.rollback()
        print(f'      ERRO em {table}: {e}')
        pg_conn.close()
        sys.exit(1)

pg_conn.commit()

# ── 4. Corrigir sequences de auto-increment ───────────────────────────────────
print('[4/4] A corrigir sequences de auto-increment...')

for table in TABLES:
    try:
        pg_cur.execute(f"SELECT MAX(id) FROM {table}")
        max_id = pg_cur.fetchone()[0]
        if max_id:
            pg_cur.execute(f"SELECT setval(pg_get_serial_sequence('{table}', 'id'), {max_id})")
            print(f'      {table}: sequence -> {max_id}')
    except Exception:
        pass  # tabelas sem coluna id

pg_conn.commit()
pg_conn.close()

print()
print('Migração concluída com sucesso!')
print('Pode agora iniciar a aplicação com o PostgreSQL.')

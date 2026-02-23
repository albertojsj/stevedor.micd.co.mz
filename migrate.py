"""
Flask-Migrate helper — use este script para gerir migrações de esquema.

Uso:
    python migrate.py init      # inicializar pasta migrations/ (só na primeira vez)
    python migrate.py migrate   # gerar script de migração automático
    python migrate.py upgrade   # aplicar migrações pendentes
    python migrate.py downgrade # reverter última migração
    python migrate.py history   # ver histórico de migrações
"""
from flask_migrate import init, migrate, upgrade, downgrade, history
from app import create_app, db

app = create_app()

if __name__ == '__main__':
    import sys
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'upgrade'

    with app.app_context():
        if cmd == 'init':
            init()
        elif cmd == 'migrate':
            msg = sys.argv[2] if len(sys.argv) > 2 else 'auto migration'
            migrate(message=msg)
        elif cmd == 'upgrade':
            upgrade()
        elif cmd == 'downgrade':
            downgrade()
        elif cmd == 'history':
            history()
        else:
            print(f'Comando desconhecido: {cmd}')
            print('Comandos válidos: init, migrate, upgrade, downgrade, history')
            sys.exit(1)

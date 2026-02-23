# MICD Stevedore System

**MICD - Maputo Intermodal Container Depot, SA**

Sistema web Flask/Python para gestão de requisições de pessoal de estiva portuária.

## Funcionalidades

- **5 Roles de utilizador**: Requisitor, Supervisor Interno, Supervisor de Estiva, Validador, Admin
- **Fluxo de aprovação multi-etapa**: Submissão → Aprovação Interna → Alocação → Validação
- **Notificações por email** em cada etapa do workflow
- **Divisões**: Armazém, Slab, Depot, Container Repair, HSE
- **Tipos de staff**: Estivadores (Grupo 6/8/10), Operadores, ITV, Forklift, Reachstacker, Payloader, Serviços Gerais
- **Bookings opcionais** por divisão
- **Exportação PDF** profissional de requisições
- **Relatórios** por período com exportação PDF
- **Painel de administração** CRUD para utilizadores, divisões e trabalhadores

## Instalação

```bash
pip install -r requirements.txt
cp .env.example .env
# Edite o .env com as suas configurações
python run.py
```

## Credenciais Demo

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@stevedore.com | Admin@2024 |
| Requisitor | requisitor@stevedore.com | Req@2024 |
| Sup. Interno | supervisor.interno@stevedore.com | Sup@2024 |
| Sup. Estiva | supervisor.estiva@stevedore.com | Est@2024 |
| Validador | validador@stevedore.com | Val@2024 |

## Configuração SMTP (Gmail)

1. Ativar autenticação de 2 fatores na conta Google
2. Criar App Password em: Google Account → Security → App Passwords
3. Configurar no `.env`:
   ```
   MAIL_USERNAME=seu-email@gmail.com
   MAIL_PASSWORD=sua-app-password
   ```

## Acesso

Após iniciar, aceda em: `http://localhost:5000`

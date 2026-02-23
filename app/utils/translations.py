"""
MICD Stevedore — UI Translations (PT / EN)
Usage in templates:  {{ t('key') }}
"""

TRANSLATIONS = {

    # ── Sidebar / Navigation ────────────────────────────────────────────────
    'nav_main':              {'pt': 'Principal',          'en': 'Main'},
    'nav_dashboard':         {'pt': 'Dashboard',          'en': 'Dashboard'},
    'nav_requisitions':      {'pt': 'Requisições',        'en': 'Requisitions'},
    'nav_new_requisition':   {'pt': 'Nova Requisição',    'en': 'New Requisition'},
    'nav_reports':           {'pt': 'Relatórios',         'en': 'Reports'},
    'nav_administration':    {'pt': 'Administração',      'en': 'Administration'},
    'nav_admin_panel':       {'pt': 'Painel Admin',       'en': 'Admin Panel'},
    'nav_overview':          {'pt': 'Visão Geral',        'en': 'Overview'},
    'nav_end_session':       {'pt': 'Terminar Sessão',    'en': 'Sign Out'},
    'nav_stevedore_system':  {'pt': 'Sistema de Estiva',  'en': 'Stevedore System'},
    'nav_micd_stevedore':    {'pt': 'MICD Stevedore',     'en': 'MICD Stevedore'},

    # ── Topbar ───────────────────────────────────────────────────────────────
    'lang_portuguese':       {'pt': '🇲🇿 Português',      'en': '🇲🇿 Português'},
    'lang_english':          {'pt': '🇬🇧 English',        'en': '🇬🇧 English'},

    # ── Login page ───────────────────────────────────────────────────────────
    'login_title':           {'pt': 'Login - MICD Stevedore',   'en': 'Login - MICD Stevedore'},
    'login_subtitle':        {'pt': 'Maputo Intermodal Container Depot, SA',
                              'en': 'Maputo Intermodal Container Depot, SA'},
    'login_email':           {'pt': 'Email',                    'en': 'Email'},
    'login_password':        {'pt': 'Password',                 'en': 'Password'},
    'login_remember':        {'pt': 'Manter sessão iniciada',   'en': 'Keep me signed in'},
    'login_submit':          {'pt': 'Entrar no Sistema',        'en': 'Sign In'},
    'login_forgot_password': {'pt': 'Esqueceu a password?',      'en': 'Forgot your password?'},

    # ── Forgot / Reset Password ───────────────────────────────────────────────
    'forgot_pw_title':       {'pt': 'Recuperar Password',        'en': 'Password Recovery'},
    'forgot_pw_heading':     {'pt': 'Recuperação de Password',   'en': 'Password Recovery'},
    'forgot_pw_info':        {'pt': 'Introduza o seu email. Se existir uma conta associada, receberá um link para redefinir a password.',
                              'en': 'Enter your email. If an account is associated, you will receive a link to reset your password.'},
    'forgot_pw_send':        {'pt': 'Enviar Link de Recuperação','en': 'Send Recovery Link'},
    'forgot_pw_back_login':  {'pt': 'Voltar ao Login',           'en': 'Back to Login'},

    'reset_pw_title':        {'pt': 'Nova Password',             'en': 'New Password'},
    'reset_pw_heading':      {'pt': 'Definir Nova Password',     'en': 'Set New Password'},
    'reset_pw_info':         {'pt': 'Escolha uma nova password segura para a sua conta.',
                              'en': 'Choose a strong new password for your account.'},
    'reset_pw_new':          {'pt': 'Nova Password',             'en': 'New Password'},
    'reset_pw_confirm':      {'pt': 'Confirmar Password',        'en': 'Confirm Password'},
    'reset_pw_min_chars':    {'pt': 'Mínimo 8 caracteres.',      'en': 'Minimum 8 characters.'},
    'reset_pw_mismatch':     {'pt': 'As passwords não coincidem.','en': 'Passwords do not match.'},
    'reset_pw_save':         {'pt': 'Guardar Nova Password',     'en': 'Save New Password'},

    # ── Common actions ───────────────────────────────────────────────────────
    'btn_manage':            {'pt': 'Gerir',      'en': 'Manage'},
    'btn_view':              {'pt': 'Ver',         'en': 'View'},
    'btn_save':              {'pt': 'Guardar',     'en': 'Save'},
    'btn_cancel':            {'pt': 'Cancelar',    'en': 'Cancel'},
    'btn_filter':            {'pt': 'Filtrar',     'en': 'Filter'},
    'btn_clear':             {'pt': 'Limpar',      'en': 'Clear'},
    'btn_back':              {'pt': 'Voltar',      'en': 'Back'},
    'btn_delete':            {'pt': 'Eliminar',    'en': 'Delete'},
    'btn_edit':              {'pt': 'Editar',      'en': 'Edit'},
    'btn_new':               {'pt': 'Novo',        'en': 'New'},
    'btn_add':               {'pt': 'Adicionar',   'en': 'Add'},
    'btn_export_pdf':        {'pt': 'Exportar PDF','en': 'Export PDF'},

    # ── Common fields ────────────────────────────────────────────────────────
    'field_name':            {'pt': 'Nome',              'en': 'Name'},
    'field_email':           {'pt': 'Email',             'en': 'Email'},
    'field_role':            {'pt': 'Role',              'en': 'Role'},
    'field_department':      {'pt': 'Departamento',      'en': 'Department'},
    'field_status':          {'pt': 'Estado',            'en': 'Status'},
    'field_created_at':      {'pt': 'Criado em',         'en': 'Created at'},
    'field_actions':         {'pt': 'Ações',             'en': 'Actions'},
    'field_description':     {'pt': 'Descrição',         'en': 'Description'},
    'field_code':            {'pt': 'Código',            'en': 'Code'},
    'field_notes':           {'pt': 'Notas',             'en': 'Notes'},
    'field_date':            {'pt': 'Data',              'en': 'Date'},
    'field_date_from':       {'pt': 'Data De',           'en': 'Date From'},
    'field_date_to':         {'pt': 'Data Até',          'en': 'Date To'},
    'field_shift':           {'pt': 'Shift',             'en': 'Shift'},
    'field_reference':       {'pt': 'Referência',        'en': 'Reference'},
    'field_created_by':      {'pt': 'Criado por',        'en': 'Created by'},
    'field_workers':         {'pt': 'Workers',           'en': 'Workers'},
    'field_divisions':       {'pt': 'Divisões',          'en': 'Divisions'},
    'field_total':           {'pt': 'Total',             'en': 'Total'},
    'field_all':             {'pt': 'Todos',             'en': 'All'},
    'field_active':          {'pt': 'Ativo',             'en': 'Active'},
    'field_inactive':        {'pt': 'Inativo',           'en': 'Inactive'},
    'field_optional':        {'pt': 'opcional',          'en': 'optional'},
    'field_required':        {'pt': 'obrigatório',       'en': 'required'},
    'field_password':        {'pt': 'Password',          'en': 'Password'},
    'field_full_name':       {'pt': 'Nome Completo',     'en': 'Full Name'},
    'field_category':        {'pt': 'Categoria',         'en': 'Category'},
    'field_user':            {'pt': 'Utilizador',        'en': 'User'},
    'field_period':          {'pt': 'Período',           'en': 'Period'},

    # ── Status values ────────────────────────────────────────────────────────
    'status_all':                  {'pt': 'Todos',                  'en': 'All'},
    'status_submitted':            {'pt': 'Submetido',              'en': 'Submitted'},
    'status_approved_internal':    {'pt': 'Aprovado Internamente',  'en': 'Internally Approved'},
    'status_changes_requested':    {'pt': 'Alterações Solicitadas', 'en': 'Changes Requested'},
    'status_allocated':            {'pt': 'Alocado',                'en': 'Allocated'},
    'status_validated':            {'pt': 'Validado',               'en': 'Validated'},
    'status_hse_pending':              {'pt': 'Aguarda HSE',               'en': 'Awaiting HSE'},
    'status_reconciliation_pending':   {'pt': 'Aguarda Reconciliação',     'en': 'Awaiting Reconciliation'},
    'status_rejected':             {'pt': 'Rejeitado',              'en': 'Rejected'},
    'status_reconciled':           {'pt': 'Reconciliado',           'en': 'Reconciled'},

    # ── Dashboard ────────────────────────────────────────────────────────────
    'dash_title':            {'pt': 'Dashboard',                  'en': 'Dashboard'},
    'dash_total_req':        {'pt': 'Total Requisições',          'en': 'Total Requisitions'},
    'dash_pending':          {'pt': 'Pendentes',                  'en': 'Pending'},
    'dash_allocated':        {'pt': 'Alocadas',                   'en': 'Allocated'},
    'dash_validated':        {'pt': 'Validadas',                  'en': 'Validated'},
    'dash_pending_actions':  {'pt': 'Ações Pendentes',            'en': 'Pending Actions'},
    'dash_recent_req':       {'pt': 'Requisições Recentes',       'en': 'Recent Requisitions'},
    'dash_view_all':         {'pt': 'Ver todas',                  'en': 'View all'},
    'dash_no_req':           {'pt': 'Nenhuma requisição encontrada.', 'en': 'No requisitions found.'},
    'dash_create_first':     {'pt': 'Criar Primeira Requisição',  'en': 'Create First Requisition'},
    'dash_req_date':         {'pt': 'Data Requisição',            'en': 'Requisition Date'},
    'dash_alloc_matrix_title': {'pt': 'Alocação por Empresa de Estiva e Tipo de Operador',
                                'en': 'Allocation by Stevedore Company and Operator Type'},
    'dash_alloc_matrix_sub':   {'pt': 'Total de trabalhadores alocados (todas as requisições)',
                                'en': 'Total workers allocated (all requisitions)'},
    'dash_company':            {'pt': 'Empresa de Estiva',        'en': 'Stevedore Company'},

    # ── Requisitions list ────────────────────────────────────────────────────
    'list_title':            {'pt': 'Lista de Requisições',       'en': 'Requisition List'},
    'list_new_req':          {'pt': 'Nova Requisição',            'en': 'New Requisition'},
    'list_no_req':           {'pt': 'Nenhuma requisição encontrada.', 'en': 'No requisitions found.'},
    'list_create_new':       {'pt': 'Criar Nova Requisição',      'en': 'Create New Requisition'},
    'list_created_at':       {'pt': 'Criado em',                  'en': 'Created at'},

    # ── New/View Requisition ──────────────────────────────────────────────────
    'req_title_new':         {'pt': 'Nova Requisição de Estivadores', 'en': 'New Stevedore Requisition'},
    'req_date':              {'pt': 'Data da Requisição',         'en': 'Requisition Date'},
    'req_shift':             {'pt': 'Shift',                      'en': 'Shift'},
    'req_select_shift':      {'pt': 'Selecione o shift...',       'en': 'Select shift...'},
    'req_divisions_staff':   {'pt': 'Divisões e Staff Necessário','en': 'Divisions & Required Staff'},
    'req_divisions_help':    {'pt': 'Selecione as divisões que necessitam de pessoal e indique as quantidades.',
                              'en': 'Select the divisions that need staff and specify the quantities.'},
    'req_other_divisions':   {'pt': 'Outras Divisões',            'en': 'Other Divisions'},
    'req_bookings':          {'pt': 'Bookings (separados por vírgula)', 'en': 'Bookings (comma-separated)'},
    'req_bookings_ph':       {'pt': 'ex: BKG001, BKG002',         'en': 'e.g.: BKG001, BKG002'},
    'req_bookings_help':     {'pt': 'Opcional. Liste os números de booking associados.',
                              'en': 'Optional. List the associated booking numbers.'},
    'req_extra_notes':       {'pt': 'Notas Adicionais',           'en': 'Additional Notes'},
    'req_notes_ph':          {'pt': 'Informações adicionais para esta divisão...', 'en': 'Additional info for this division...'},
    'req_submit':            {'pt': 'Submeter Requisição',        'en': 'Submit Requisition'},
    'req_workers_label':     {'pt': 'workers',                    'en': 'workers'},

    # View requisition
    'req_view_created_by':   {'pt': 'Criado por',                 'en': 'Created by'},
    'req_view_created_at':   {'pt': 'em',                         'en': 'on'},
    'req_view_total_workers':{'pt': 'Total Workers',              'en': 'Total Workers'},
    'req_view_bookings':     {'pt': 'Bookings',                   'en': 'Bookings'},
    'req_view_staff_type':   {'pt': 'Tipo de Staff',              'en': 'Staff Type'},
    'req_view_requested':    {'pt': 'Solicitado',                 'en': 'Requested'},
    'req_view_alloc_by_co':  {'pt': 'Alocado por Empresa',        'en': 'Allocated by Company'},
    'req_export_all':        {'pt': 'Todas as Empresas',          'en': 'All Companies'},
    'req_export_for':        {'pt': 'Exportar PDF para:',         'en': 'Export PDF for:'},
    'req_validation_doc':    {'pt': 'Documento de Validação',     'en': 'Validation Document'},
    'req_hse_doc':           {'pt': 'Lista HSE (Entrada)',         'en': 'HSE List (Entry)'},

    # Workflow steps
    'wf_approval_flow':      {'pt': 'Fluxo de Aprovação',         'en': 'Approval Flow'},
    'wf_submission':         {'pt': 'Submissão',                  'en': 'Submission'},
    'wf_approval_alloc':     {'pt': 'Aprovação + Alocação',       'en': 'Approval + Allocation'},
    'wf_changes_requested':  {'pt': 'Alterações solicitadas',     'en': 'Changes requested'},
    'wf_waiting':            {'pt': 'Aguardando...',              'en': 'Waiting...'},
    'wf_validation':         {'pt': 'Validação pelo Requisitor',  'en': 'Validation by Requisitor'},
    'wf_hse_upload':         {'pt': 'Upload Lista HSE (Entrada MICD)', 'en': 'HSE Upload (MICD Entry List)'},
    'wf_reconciliation':     {'pt': 'Reconciliação',              'en': 'Reconciliation'},

    # Action cards (right panel)
    'act_approve_alloc':     {'pt': 'Aprovação e Alocação',       'en': 'Approval & Allocation'},
    'act_approval_notes':    {'pt': 'Notas de Aprovação (opcional)', 'en': 'Approval Notes (optional)'},
    'act_alloc_by_company':  {'pt': 'Alocação por Empresa de Estiva', 'en': 'Allocation by Stevedore Company'},
    'act_requested':         {'pt': 'solicitados',                'en': 'requested'},
    'act_select_company':    {'pt': 'Selecione empresa...',       'en': 'Select company...'},
    'act_approve_btn':       {'pt': 'Aprovar e Alocar',           'en': 'Approve & Allocate'},
    'act_request_changes':   {'pt': 'Solicitar Alterações',       'en': 'Request Changes'},
    'act_own_req_info':      {'pt': 'Não pode aprovar a sua própria requisição.', 'en': 'You cannot approve your own requisition.'},
    'act_changes_title':     {'pt': 'Alterações Solicitadas',     'en': 'Changes Requested'},
    'act_resubmit':          {'pt': 'Resubmeter Requisição',      'en': 'Resubmit Requisition'},
    'act_validate_title':    {'pt': 'Validação — Confirmar Recepção', 'en': 'Validation — Confirm Receipt'},
    'act_validate_doc':      {'pt': 'Documento da Empresa de Estiva *', 'en': 'Stevedore Company Document *'},
    'act_validate_doc_help': {'pt': 'Upload do documento entregue pela empresa de estiva.',
                              'en': 'Upload the document delivered by the stevedore company.'},
    'act_confirm_receipt':   {'pt': 'Confirmar Recepção',         'en': 'Confirm Receipt'},
    'act_reject':            {'pt': 'Rejeitar',                   'en': 'Reject'},
    'act_reconcile_title':   {'pt': 'Reconciliação',              'en': 'Reconciliation'},
    'act_confirm_reconcile': {'pt': 'Confirmar Reconciliação',    'en': 'Confirm Reconciliation'},
    'act_hse_title':         {'pt': 'Upload Lista de Entrada HSE', 'en': 'HSE Entry List Upload'},
    'act_hse_doc':           {'pt': 'Lista de Registo de Entrada na MICD *', 'en': 'MICD Entry Registry List *'},
    'act_hse_doc_help':      {'pt': 'Upload da lista de registo de entrada na MICD (Departamento HSE).',
                              'en': 'Upload the MICD entry registry list (HSE Department).'},
    'act_hse_upload_btn':    {'pt': 'Carregar Lista HSE',         'en': 'Upload HSE List'},
    'act_notes_badge_approval':     {'pt': 'Aprovação',           'en': 'Approval'},
    'act_notes_badge_validation':   {'pt': 'Validação',           'en': 'Validation'},
    'act_notes_badge_hse':          {'pt': 'HSE',                 'en': 'HSE'},
    'act_notes_badge_reconciliation':{'pt': 'Reconciliação',      'en': 'Reconciliation'},
    'act_notes_section':     {'pt': 'Notas',                      'en': 'Notes'},

    # ── Admin — Overview ──────────────────────────────────────────────────────
    'admin_title':           {'pt': 'Administração - MICD Stevedore', 'en': 'Administration - MICD Stevedore'},
    'admin_panel':           {'pt': 'Painel de Administração',    'en': 'Administration Panel'},
    'admin_users':           {'pt': 'Utilizadores',               'en': 'Users'},
    'admin_roles':           {'pt': 'Roles',                      'en': 'Roles'},
    'admin_departments':     {'pt': 'Departamentos',              'en': 'Departments'},
    'admin_divisions':       {'pt': 'Divisões',                   'en': 'Divisions'},
    'admin_operator_types':  {'pt': 'Tipos de Operador',          'en': 'Operator Types'},
    'admin_esteva_companies':{'pt': 'Empresas de Estiva',         'en': 'Stevedore Companies'},
    'admin_shifts':          {'pt': 'Shifts',                     'en': 'Shifts'},
    'admin_audit_trail':     {'pt': 'Audit Trail',                'en': 'Audit Trail'},
    'admin_permissions':     {'pt': 'Permissões',                 'en': 'Permissions'},

    # ── Users ────────────────────────────────────────────────────────────────
    'users_title':           {'pt': 'Gestão de Utilizadores',     'en': 'User Management'},
    'users_new':             {'pt': 'Novo Utilizador',            'en': 'New User'},
    'users_edit':            {'pt': 'Editar Utilizador',          'en': 'Edit User'},
    'users_active':          {'pt': 'Ativo',                      'en': 'Active'},
    'users_inactive':        {'pt': 'Inativo',                    'en': 'Inactive'},
    'users_active_check':    {'pt': 'Utilizador Ativo',           'en': 'Active User'},
    'users_password_keep':   {'pt': '(deixar em branco para manter)', 'en': '(leave blank to keep)'},
    'users_delete_confirm':  {'pt': 'Eliminar utilizador',        'en': 'Delete user'},
    'users_role_select':     {'pt': 'Selecionar...',              'en': 'Select...'},

    # role descriptions in user form
    'role_requisitor_desc':         {'pt': 'Requisitor — cria requisições e valida recepção',
                                     'en': 'Requisitor — creates requisitions and validates receipt'},
    'role_sup_interno_desc':        {'pt': 'Supervisor Interno — aprova e aloca pessoal',
                                     'en': 'Internal Supervisor — approves and allocates staff'},
    'role_sup_estiva_desc':         {'pt': 'Supervisor de Estiva — aloca pessoal por empresa',
                                     'en': 'Stevedore Supervisor — allocates staff by company'},
    'role_validador_desc':          {'pt': 'Validador — confirma recepção de pessoal',
                                     'en': 'Validator — confirms receipt of staff'},
    'role_hse_desc':                {'pt': 'HSE — carrega lista de registo de entrada na MICD',
                                     'en': 'HSE — uploads MICD entry registry list'},
    'role_reconciliador_desc':      {'pt': 'Reconciliador — reconcilia requisições',
                                     'en': 'Reconciliator — reconciles requisitions'},
    'role_visualizador_desc':       {'pt': 'Visualizador — apenas consulta e exporta documentos',
                                     'en': 'Viewer — read-only access and document export'},
    'role_admin_desc':              {'pt': 'Administrador — acesso total',
                                     'en': 'Administrator — full access'},

    # role hints (JS)
    'hint_requisitor':       {'pt': 'Pode criar requisições e confirmar a recepção de pessoal (validação).',
                              'en': 'Can create requisitions and confirm receipt of staff (validation).'},
    'hint_sup_interno':      {'pt': 'Pode aprovar requisições e alocar pessoal por empresa de estiva. Tem acesso ao Painel Admin.',
                              'en': 'Can approve requisitions and allocate staff by stevedore company. Has access to Admin Panel.'},
    'hint_sup_estiva':       {'pt': 'Pode alocar pessoal por empresa de estiva. Tem acesso ao Painel Admin.',
                              'en': 'Can allocate staff by stevedore company. Has access to Admin Panel.'},
    'hint_validador':        {'pt': 'Pode confirmar a recepção de pessoal (validação).',
                              'en': 'Can confirm receipt of staff (validation).'},
    'hint_hse':              {'pt': 'Carrega a lista de registo de entrada na MICD (Departamento HSE).',
                              'en': 'Uploads the MICD entry registry list (HSE Department).'},
    'hint_reconciliador':    {'pt': 'Pode reconciliar requisições após validação e upload HSE.',
                              'en': 'Can reconcile requisitions after validation and HSE upload.'},
    'hint_visualizador':     {'pt': 'Apenas pode consultar requisições, ver relatórios e exportar documentos PDF. Não cria nem altera dados.',
                              'en': 'Can only view requisitions, see reports and export PDF documents. Cannot create or modify data.'},
    'hint_admin':            {'pt': 'Acesso total ao sistema — todas as permissões.',
                              'en': 'Full system access — all permissions.'},

    # ── Departments ──────────────────────────────────────────────────────────
    'dept_title':            {'pt': 'Departamentos',              'en': 'Departments'},
    'dept_new':              {'pt': 'Novo Departamento',          'en': 'New Department'},
    'dept_edit':             {'pt': 'Editar Departamento',        'en': 'Edit Department'},
    'dept_delete_confirm':   {'pt': 'Eliminar departamento',      'en': 'Delete department'},
    'dept_no_divisions':     {'pt': 'Nenhuma divisão',            'en': 'No divisions'},

    # ── Divisions ────────────────────────────────────────────────────────────
    'div_title':             {'pt': 'Divisões',                   'en': 'Divisions'},
    'div_new':               {'pt': 'Nova Divisão',               'en': 'New Division'},
    'div_edit':              {'pt': 'Editar Divisão',             'en': 'Edit Division'},
    'div_delete_confirm':    {'pt': 'Eliminar divisão',           'en': 'Delete division'},

    # ── Operator Types ───────────────────────────────────────────────────────
    'ot_title':              {'pt': 'Tipos de Operador',          'en': 'Operator Types'},
    'ot_new':                {'pt': 'Novo Tipo de Operador',      'en': 'New Operator Type'},
    'ot_edit':               {'pt': 'Editar Tipo de Operador',    'en': 'Edit Operator Type'},
    'ot_delete_confirm':     {'pt': 'Eliminar tipo de operador',  'en': 'Delete operator type'},

    # ── Esteva Companies ─────────────────────────────────────────────────────
    'co_title':              {'pt': 'Empresas de Estiva',         'en': 'Stevedore Companies'},
    'co_new':                {'pt': 'Nova Empresa',               'en': 'New Company'},
    'co_edit':               {'pt': 'Editar Empresa',             'en': 'Edit Company'},
    'co_delete_confirm':     {'pt': 'Eliminar empresa',           'en': 'Delete company'},

    # ── Shifts ───────────────────────────────────────────────────────────────
    'shift_title':           {'pt': 'Shifts',                     'en': 'Shifts'},
    'shift_new':             {'pt': 'Novo Shift',                 'en': 'New Shift'},
    'shift_edit':            {'pt': 'Editar Shift',               'en': 'Edit Shift'},
    'shift_delete_confirm':  {'pt': 'Eliminar shift',             'en': 'Delete shift'},
    'shift_start':           {'pt': 'Hora Início',                'en': 'Start Time'},
    'shift_end':             {'pt': 'Hora Fim',                   'en': 'End Time'},

    # ── Audit Trail ──────────────────────────────────────────────────────────
    'audit_title':           {'pt': 'Audit Trail — Histórico de Acções', 'en': 'Audit Trail — Action History'},
    'audit_all_categories':  {'pt': 'Todas as categorias',        'en': 'All categories'},
    'audit_all_users':       {'pt': 'Todos os utilizadores',      'en': 'All users'},
    'audit_action_log':      {'pt': 'Registo de Acções',          'en': 'Action Log'},
    'audit_max_records':     {'pt': 'Máximo 500 registos por consulta — use filtros para refinar',
                              'en': 'Maximum 500 records per query — use filters to refine'},
    'audit_no_records':      {'pt': 'Nenhum registo encontrado para os filtros seleccionados.',
                              'en': 'No records found for the selected filters.'},
    'audit_col_datetime':    {'pt': 'Data / Hora',                'en': 'Date / Time'},
    'audit_col_category':    {'pt': 'Categoria',                  'en': 'Category'},
    'audit_col_user':        {'pt': 'Utilizador',                 'en': 'User'},
    'audit_col_action':      {'pt': 'Acção / Descrição',          'en': 'Action / Description'},
    'audit_col_target':      {'pt': 'Alvo',                       'en': 'Target'},
    'audit_cat_auth':        {'pt': 'Autenticação',               'en': 'Authentication'},
    'audit_cat_req':         {'pt': 'Requisição',                 'en': 'Requisition'},
    'audit_cat_user':        {'pt': 'Utilizador',                 'en': 'User'},
    'audit_cat_perm':        {'pt': 'Permissão',                  'en': 'Permission'},
    'audit_cat_admin':       {'pt': 'Admin',                      'en': 'Admin'},

    # ── Permissions ──────────────────────────────────────────────────────────
    'perm_title':            {'pt': 'Gestão de Permissões',       'en': 'Permission Management'},
    'perm_save':             {'pt': 'Guardar Permissões',         'en': 'Save Permissions'},
    'perm_role_default':     {'pt': 'Padrão do Role',             'en': 'Role Default'},
    'perm_custom':           {'pt': 'Personalizado',              'en': 'Custom'},
    'perm_user':             {'pt': 'Utilizador',                 'en': 'User'},
    'perm_legend_granted':   {'pt': 'Garantida pelo role',        'en': 'Granted by role'},
    'perm_legend_custom':    {'pt': 'Permissão personalizada',    'en': 'Custom permission'},

    # ── Roles ────────────────────────────────────────────────────────────────
    'roles_title':           {'pt': 'Roles do Sistema',           'en': 'System Roles'},
    'roles_permissions':     {'pt': 'Permissões',                 'en': 'Permissions'},
    'roles_detail_title':    {'pt': 'Detalhe do Role',            'en': 'Role Detail'},
    'roles_default_perms':   {'pt': 'Permissões Padrão',          'en': 'Default Permissions'},
    'roles_users_with_role': {'pt': 'Utilizadores com este Role', 'en': 'Users with this Role'},

    # ── Reports ──────────────────────────────────────────────────────────────
    'rep_title':             {'pt': 'Relatórios',                 'en': 'Reports'},
    'rep_period':            {'pt': 'Período',                    'en': 'Period'},
    'rep_today':             {'pt': 'Hoje',                       'en': 'Today'},
    'rep_this_month':        {'pt': 'Este Mês',                   'en': 'This Month'},
    'rep_this_year':         {'pt': 'Este Ano',                   'en': 'This Year'},
    'rep_custom':            {'pt': 'Personalizado',              'en': 'Custom'},
    'rep_from':              {'pt': 'De',                         'en': 'From'},
    'rep_to':                {'pt': 'Até',                        'en': 'To'},
    'rep_total_req':         {'pt': 'Total Requisições',          'en': 'Total Requisitions'},
    'rep_total_workers':     {'pt': 'Total Workers',              'en': 'Total Workers'},
    'rep_pending':           {'pt': 'Pendentes',                  'en': 'Pending'},
    'rep_validated':          {'pt': 'Validadas',                      'en': 'Validated'},
    'rep_reconciled':         {'pt': 'Reconciliadas',                  'en': 'Reconciled'},
    'rep_by_division':        {'pt': 'Por Divisão',                    'en': 'By Division'},
    'rep_division':           {'pt': 'Divisão',                        'en': 'Division'},
    'rep_by_company':         {'pt': 'Por Empresa de Estiva',          'en': 'By Stevedore Company'},
    'rep_company':            {'pt': 'Empresa de Estiva',              'en': 'Stevedore Company'},
    'rep_all_companies':      {'pt': 'Todas as Empresas',              'en': 'All Companies'},
    'rep_workers_allocated':  {'pt': 'Trabalhadores Alocados',         'en': 'Workers Allocated'},
    'rep_companies_alloc':    {'pt': 'Empresas de Estiva',             'en': 'Stevedore Companies'},
    'rep_no_data':            {'pt': 'Sem dados para o período.',       'en': 'No data for this period.'},
    'rep_req_list':           {'pt': 'Lista de Requisições',           'en': 'Requisition List'},
    'rep_no_req':             {'pt': 'Nenhuma requisição no período selecionado.',
                               'en': 'No requisitions in the selected period.'},
    'rep_approved':           {'pt': 'Aprovado',                       'en': 'Approved'},

    # ── Generic ──────────────────────────────────────────────────────────────
    'generic_no_data':       {'pt': 'Nenhum registo encontrado.', 'en': 'No records found.'},
    'generic_confirm_delete':{'pt': 'Tem a certeza?',             'en': 'Are you sure?'},
    'generic_loading':       {'pt': 'A carregar...',              'en': 'Loading...'},
    'generic_select':        {'pt': 'Selecionar...',              'en': 'Select...'},
}


def get_translation(key: str, lang: str) -> str:
    """Return the translated string for key in lang. Falls back to PT."""
    entry = TRANSLATIONS.get(key)
    if entry is None:
        return key  # key not found — return key itself so it's visible
    return entry.get(lang) or entry.get('pt') or key


def make_translator(lang: str):
    """Return a callable t(key) bound to lang."""
    def t(key: str) -> str:
        return get_translation(key, lang)
    return t

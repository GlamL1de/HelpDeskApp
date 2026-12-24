import streamlit as st
from pathlib import Path
import pandas as pd
from types import SimpleNamespace
from datetime import datetime, time

from modules.import_service import preview_tickets_import, apply_tickets_import
from modules.bulk_service import (
    bulk_assign_tickets, bulk_close_tickets, bulk_change_priority,
)
from modules.backup_service import (
    create_backup, list_backups, verify_backup, restore_backup,
)
from modules.audit_service import list_actions
from modules.analytics_service import analytics_report
from modules.export_service import (
    tickets_to_csv, tickets_to_xlsx, users_to_csv, actions_to_csv,
    analytics_report_to_csv,
)
from modules.notification_service import (
    get_notifications, unread_count, mark_read, mark_all_read,
)
from modules.user_service import (
    register_account, authenticate, get_user, list_users, list_users_filtered,
    update_user, delete_user, block_user, unblock_user, change_role,
    change_password, user_statistics,
)
from modules.rbac import has_permission
from storage.repository import Repository
from modules.ticket_service import (
    create_ticket, assign_ticket, resolve_ticket, close_ticket,
    archive_ticket, restore_ticket, update_ticket, search_tickets,
)
from modules.comment_service import add_comment, get_ticket_comments, delete_comment
from modules.report_service import status_summary, priority_summary, build_queue, agent_load

DATA_FILE = Path("storage/data.json")


def get_repo():
    return Repository(DATA_FILE)


def has_admin_with_password(repo):
    return any(u.role == "admin" and u.password_hash and not u.is_blocked
               for u in repo.users)


def bootstrap_admin(repo):
    st.warning("В системе нет администратора с паролем. Создайте первого администратора.")
    with st.form("bootstrap"):
        username = st.text_input("Логин")
        password = st.text_input("Пароль", type="password")
        name = st.text_input("Имя")
        email = st.text_input("Email")
        if st.form_submit_button("Создать администратора"):
            try:
                register_account(repo, username, password, name, email, "admin")
                st.success("Администратор создан. Войдите.")
                st.rerun()
            except ValueError as e:
                st.error(str(e))


def login_screen(repo):
    st.title("Вход в HelpDesk Mini")
    with st.form("login"):
        username = st.text_input("Логин")
        password = st.text_input("Пароль", type="password")
        if st.form_submit_button("Войти"):
            try:
                u = authenticate(repo, username, password)
                st.session_state["user_id"] = u.id
                st.rerun()
            except ValueError as e:
                st.error(str(e))


def main():
    st.set_page_config(page_title="HelpDesk Mini", layout="wide")
    repo = get_repo()

    if not has_admin_with_password(repo):
        bootstrap_admin(repo)
        return

    if "user_id" not in st.session_state:
        login_screen(repo)
        return

    if viewer.role == "admin":
        pages.append("Админ-панель")
        pages.append("Резервные копии")
        pages.append("Архив")

    try:
        viewer = get_user(repo, st.session_state["user_id"])
    except ValueError:
        st.session_state.clear()
        st.rerun()
        return

    if viewer.is_blocked:
        st.error("Ваша учётная запись заблокирована")
        if st.button("Выйти"):
            st.session_state.clear()
            st.rerun()
        return

    st.sidebar.title("HelpDesk Mini")
    st.sidebar.write(f"**{viewer.name}**")
    st.sidebar.caption(f"Роль: {viewer.role}")
    unread = unread_count(repo, viewer.id)
    st.sidebar.write(f"Непрочитанных уведомлений: **{unread}**")
    if st.sidebar.button("Выйти"):
        st.session_state.clear()
        st.rerun()

    pages = ["Заявки", "Уведомления", "Профиль"]
    if has_permission(viewer.role, "analytics.view"):
        pages.append("Аналитика")
    if has_permission(viewer.role, "ticket.assign"):
        pages.append("Массовые операции")
    if has_permission(viewer.role, "ticket.assign"):
        pages.append("Импорт")
    if has_permission(viewer.role, "user.read_all"):
        pages.append("Пользователи")
    if has_permission(viewer.role, "journal.view"):
        pages.append("Журнал")
    if viewer.role == "admin":
        pages.append("Админ-панель")
        pages.append("Резервные копии")

    page = st.sidebar.radio("Раздел", pages)

    if page == "Заявки":
        tickets_page(repo, viewer)
    elif page == "Уведомления":
        notifications_page(repo, viewer)
    elif page == "Профиль":
        profile_page(repo, viewer)
    elif page == "Аналитика":
        analytics_page(repo, viewer)
    elif page == "Массовые операции":
        bulk_page(repo, viewer)
    elif page == "Импорт":
        import_page(repo, viewer)
    elif page == "Пользователи":
        users_page(repo, viewer)
    elif page == "Журнал":
        journal_page(repo)
    elif page == "Резервные копии":
        backups_page(repo, viewer)
    elif page == "Админ-панель":
        admin_page(repo, viewer)
    elif page == "Архив":
        archive_page(repo, viewer)


def tickets_page(repo, viewer):
    st.header("Заявки")
    users = list_users(repo)
    if not users:
        st.warning("Сначала создайте пользователя во вкладке «Пользователи».")
        return

    col1, col2, col3, col4 = st.columns(4)
    status_options = ["Все (без архивных)", "new", "in_progress",
                      "resolved", "closed", "archived"]
    status = col1.selectbox("Статус", status_options)
    priority = col2.selectbox("Приоритет", ["Все", "low", "medium", "high"])
    category = col3.text_input("Категория")
    query = col4.text_input("Поиск по теме/описанию")

    col5, col6, col7 = st.columns(3)
    author = col5.selectbox("Автор", ["Все"] + [u.id for u in users],
                            format_func=lambda x: "Все" if x == "Все"
                            else next((u.name for u in users if u.id == x), str(x)))
    sort_by = col6.selectbox("Сортировка",
                             ["id", "title", "priority", "status",
                              "created_at", "resolved_at"])
    sort_order = col7.selectbox("Порядок", ["asc", "desc"])

    filters = {}
    if status not in ("Все (без архивных)", "archived"):
        filters["status"] = status
    elif status == "archived":
        filters["status"] = "archived"
    if priority != "Все":
        filters["priority"] = priority
    if category.strip():
        filters["category"] = category.strip()
    if query.strip():
        filters["query"] = query.strip()
    if author != "Все":
        filters["author_id"] = author

    include_archived = (status == "archived")
    tickets = search_tickets(repo, sort_by=sort_by, sort_order=sort_order,
                             viewer=viewer, include_archived=include_archived, **filters)

    st.caption(f"Найдено: {len(tickets)}")

    if not tickets:
        st.info("По заданным условиям заявок не найдено.")
    else:
        st.dataframe([
            {"ID": t.id, "Тема": t.title, "Статус": t.status,
             "Приоритет": t.priority, "Категория": t.category,
             "Автор": t.author_id, "Исполнитель": t.assignee_id}
            for t in tickets
        ])
        c1, c2 = st.columns(2)
        c1.download_button("Экспорт CSV", tickets_to_csv(tickets),
                           file_name="tickets.csv", mime="text/csv")
        try:
            c2.download_button("Экспорт XLSX", tickets_to_xlsx(tickets),
                               file_name="tickets.xlsx",
                               mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        except RuntimeError as e:
            c2.error(str(e))
        if viewer.role == "admin":
            st.download_button("Экспорт всех заявок (CSV)",
                               tickets_to_csv(repo.tickets),
                               file_name="tickets_all.csv", mime="text/csv",
                               key="export_all_tickets")

    with st.expander("Создать заявку"):
        with st.form("create_ticket", clear_on_submit=True):
            if viewer.role == "client":
                author_choice = viewer
                st.write(f"Автор: {viewer.name}")
            else:
                author_choice = st.selectbox(
                    "Автор", users,
                    format_func=lambda u: f"{u.id}: {u.name} ({u.role})")
            title = st.text_input("Тема")
            description = st.text_area("Описание")
            category_in = st.text_input("Категория", value="general")
            pr = st.selectbox("Приоритет", ["low", "medium", "high"], index=1)
            if st.form_submit_button("Создать"):
                try:
                    t = create_ticket(repo, author_choice.id, title, description,
                                      category_in, pr, actor=viewer)
                    st.success(f"Заявка #{t.id} создана")
                    st.rerun()
                except (ValueError, PermissionError) as e:
                    st.error(str(e))

    if not tickets:
        return

    selected_id = st.selectbox("Выберите заявку", [t.id for t in tickets])
    ticket = next(t for t in tickets if t.id == selected_id)

    st.subheader(f"Заявка #{ticket.id}: {ticket.title}")
    st.write(f"**Статус:** {ticket.status} | **Приоритет:** {ticket.priority} | "
             f"**Категория:** {ticket.category}")
    st.write(f"**Автор:** {ticket.author_id} | **Исполнитель:** {ticket.assignee_id}")
    st.write(ticket.description)

    cols = st.columns(4)

    if ticket.status == "new" and has_permission(viewer.role, "ticket.assign"):
        agents = [u for u in users if u.role in ("agent", "admin")]
        if agents:
            agent = cols[0].selectbox("Агент", agents,
                                      format_func=lambda u: f"{u.id}: {u.name}",
                                      key=f"agent_{ticket.id}")
            if cols[0].button("Взять в работу", key=f"assign_{ticket.id}"):
                try:
                    assign_ticket(repo, ticket.id, agent.id, actor=viewer)
                    st.success("Заявка взята в работу")
                    st.rerun()
                except (ValueError, PermissionError) as e:
                    st.error(str(e))

    if ticket.status == "in_progress" and (
            viewer.role == "admin" or ticket.assignee_id == viewer.id):
        with st.form(f"resolve_{ticket.id}"):
            resolution = st.text_area("Текст решения")
            if st.form_submit_button("Решить"):
                try:
                    resolve_ticket(repo, ticket.id, ticket.assignee_id,
                                   resolution, actor=viewer)
                    st.success("Заявка решена")
                    st.rerun()
                except (ValueError, PermissionError) as e:
                    st.error(str(e))

    if ticket.status == "resolved" and has_permission(viewer.role, "ticket.close"):
        if cols[1].button("Закрыть", key=f"close_{ticket.id}"):
            try:
                close_ticket(repo, ticket.id, actor=viewer)
                st.success("Заявка закрыта")
                st.rerun()
            except (ValueError, PermissionError) as e:
                st.error(str(e))

    if ticket.status == "closed" and has_permission(viewer.role, "ticket.archive"):
        confirm_archive = cols[2].checkbox("Подтвердить архивирование",
                                           key=f"confirm_archive_{ticket.id}")
        if cols[2].button("Архивировать", key=f"archive_{ticket.id}"):
            if not confirm_archive:
                st.warning("Отметьте чекбокс подтверждения")
            else:
                try:
                    archive_ticket(repo, ticket.id, actor=viewer)
                    st.success("Заявка архивирована")
                    st.rerun()
                except (ValueError, PermissionError) as e:
                    st.error(str(e))

    if ticket.status == "archived" and has_permission(viewer.role, "ticket.restore"):
        confirm_restore = cols[3].checkbox("Подтвердить восстановление",
                                           key=f"confirm_restore_{ticket.id}")
        if cols[3].button("Восстановить", key=f"restore_{ticket.id}"):
            if not confirm_restore:
                st.warning("Отметьте чекбокс подтверждения")
            else:
                try:
                    restore_ticket(repo, ticket.id, actor=viewer)
                    st.success("Заявка восстановлена")
                    st.rerun()
                except (ValueError, PermissionError) as e:
                    st.error(str(e))

    if ticket.status not in ("closed", "archived") and (
            viewer.role == "admin" or ticket.author_id == viewer.id
            or ticket.assignee_id == viewer.id):
        with st.expander("Редактировать заявку"):
            with st.form(f"edit_{ticket.id}"):
                new_title = st.text_input("Тема", value=ticket.title)
                new_desc = st.text_area("Описание", value=ticket.description)
                new_cat = st.text_input("Категория", value=ticket.category)
                priorities = ["low", "medium", "high"]
                new_pri = st.selectbox("Приоритет", priorities,
                                       index=priorities.index(ticket.priority))
                if st.form_submit_button("Сохранить"):
                    try:
                        update_ticket(repo, ticket.id, title=new_title,
                                      description=new_desc, category=new_cat,
                                      priority=new_pri, actor=viewer)
                        st.success("Сохранено")
                        st.rerun()
                    except (ValueError, PermissionError) as e:
                        st.error(str(e))

    st.subheader("Комментарии")
    comments = get_ticket_comments(repo, ticket.id)
    if not comments:
        st.info("Комментариев пока нет.")
    for c in comments:
        st.write(f"**{c.author_id}** ({c.created_at}): {c.text}")
        if ticket.status not in ("closed", "archived") and (
                viewer.role == "admin" or c.author_id == viewer.id):
            if st.button("Удалить", key=f"delc_{c.id}"):
                try:
                    delete_comment(repo, c.id, actor=viewer)
                    st.success("Комментарий удалён")
                    st.rerun()
                except (ValueError, PermissionError) as e:
                    st.error(str(e))

    if ticket.status not in ("closed", "archived"):
        with st.form(f"comment_{ticket.id}", clear_on_submit=True):
            st.write(f"Автор: {viewer.name}")
            text = st.text_area("Новый комментарий")
            if st.form_submit_button("Добавить комментарий"):
                try:
                    add_comment(repo, ticket.id, viewer.id, text, actor=viewer)
                    st.success("Комментарий добавлен")
                    st.rerun()
                except (ValueError, PermissionError) as e:
                    st.error(str(e))


def notifications_page(repo, viewer):
    st.header("Уведомления")
    unread_only = st.checkbox("Только непрочитанные")
    items = get_notifications(repo, viewer.id, unread_only=unread_only)
    st.caption(f"Непрочитанных: {unread_count(repo, viewer.id)}")

    if st.button("Отметить все прочитанными"):
        n = mark_all_read(repo, viewer.id)
        st.success(f"Отмечено прочитанными: {n}")
        st.rerun()

    if not items:
        st.info("Уведомлений нет.")
        return

    for n in items:
        prefix = "🔵" if not n.is_read else "⚪"
        st.write(f"{prefix} **{n.event_type}** ({n.created_at}): {n.message}")
        if not n.is_read:
            if st.button("Прочитано", key=f"read_{n.id}"):
                mark_read(repo, n.id)
                st.rerun()


def profile_page(repo, viewer):
    st.header("Профиль")
    st.write(f"**Логин:** {viewer.username or '—'}")
    st.write(f"**Роль:** {viewer.role}")
    st.write(f"**ID:** {viewer.id}")

    with st.form("edit_profile"):
        name = st.text_input("Имя", value=viewer.name)
        email = st.text_input("Email", value=viewer.email)
        if st.form_submit_button("Сохранить"):
            try:
                update_user(repo, viewer.id, name=name, email=email, actor=viewer)
                st.success("Профиль обновлён")
                st.rerun()
            except (ValueError, PermissionError) as e:
                st.error(str(e))

    st.subheader("Смена пароля")
    with st.form("change_password"):
        old_pw = st.text_input("Старый пароль", type="password")
        new_pw = st.text_input("Новый пароль", type="password")
        new_pw2 = st.text_input("Повторите новый пароль", type="password")
        if st.form_submit_button("Сменить пароль"):
            if new_pw != new_pw2:
                st.error("Пароли не совпадают")
            else:
                try:
                    change_password(repo, viewer.id, old_pw, new_pw)
                    st.success("Пароль изменён")
                except ValueError as e:
                    st.error(str(e))


def users_page(repo, viewer):
    st.header("Пользователи")
    users = list_users(repo)

    if users:
        st.download_button("Экспорт пользователей (CSV)", users_to_csv(users),
                           file_name="users.csv", mime="text/csv")
        st.dataframe([{"ID": u.id, "Логин": u.username or "—", "Имя": u.name,
                       "Email": u.email, "Роль": u.role,
                       "Заблокирован": "да" if u.is_blocked else "нет"}
                      for u in users])
    else:
        st.info("Пользователей нет.")


def admin_page(repo, viewer):
    st.header("Админ-панель")
    stats = user_statistics(repo)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Всего пользователей", stats["total"])
    c2.metric("Заблокировано", stats["blocked"])
    c3.metric("Активных админов", stats["active_admins"])
    c4.metric("С паролем", stats["with_password"])

    st.subheader("Список пользователей")
    col1, col2, col3 = st.columns(3)
    query = col1.text_input("Поиск (имя / email / логин)")
    role_filter = col2.selectbox("Роль", ["Все", "client", "agent", "admin"])
    blocked_filter = col3.selectbox("Статус", ["Все", "Активные", "Заблокированные"])

    users = list_users_filtered(
        repo,
        query=query.strip() or None,
        role=None if role_filter == "Все" else role_filter,
        blocked=None if blocked_filter == "Все"
        else (blocked_filter == "Заблокированные"),
    )

    st.caption(f"Найдено: {len(users)}")
    if not users:
        st.info("Пользователи не найдены.")
        return

    selected = st.selectbox("Выберите пользователя", users,
                            format_func=lambda u: f"{u.id}: {u.name} ({u.role})"
                            + (" [blocked]" if u.is_blocked else ""))

    c1, c2, c3 = st.columns(3)
    roles = ["client", "agent", "admin"]
    new_role = c1.selectbox("Роль", roles, index=roles.index(selected.role),
                            key=f"role_{selected.id}")
    if c1.button("Изменить роль", key=f"chrole_{selected.id}"):
        try:
            change_role(repo, selected.id, new_role, actor=viewer)
            st.success("Роль изменена")
            st.rerun()
        except (ValueError, PermissionError) as e:
            st.error(str(e))

    if not selected.is_blocked:
        if c2.button("Заблокировать", key=f"block_{selected.id}"):
            try:
                block_user(repo, selected.id, actor=viewer)
                st.success("Пользователь заблокирован")
                st.rerun()
            except (ValueError, PermissionError) as e:
                st.error(str(e))
    else:
        if c2.button("Разблокировать", key=f"unblock_{selected.id}"):
            try:
                unblock_user(repo, selected.id, actor=viewer)
                st.success("Пользователь разблокирован")
                st.rerun()
            except (ValueError, PermissionError) as e:
                st.error(str(e))

    confirm = c3.checkbox("Подтвердить удаление", key=f"cfdel_{selected.id}")
    if c3.button("Удалить", key=f"del_{selected.id}"):
        if not confirm:
            st.warning("Отметьте чекбокс подтверждения")
        else:
            try:
                delete_user(repo, selected.id, actor=viewer)
                st.success("Пользователь удалён")
                st.rerun()
            except (ValueError, PermissionError) as e:
                st.error(str(e))

    st.subheader("Активность пользователя")
    actions = list_actions(repo, user_id=selected.id)
    st.caption(f"Записей: {len(actions)}")
    if not actions:
        st.info("Активности нет.")
    else:
        st.dataframe([{"ID": a.id, "Время": a.timestamp, "Действие": a.action_type,
                       "Объект": a.entity_type, "ID объекта": a.entity_id,
                       "Результат": a.result} for a in actions])


def analytics_page(repo, viewer):
    st.header("Аналитика")

    include_archived = st.checkbox("Учитывать архивные заявки")
    visible_tickets = search_tickets(repo, viewer=viewer, include_archived=include_archived)
    scoped = SimpleNamespace(tickets=visible_tickets)

    col1, col2 = st.columns(2)
    date_from = col1.date_input("С даты", value=None)
    date_to = col2.date_input("По дату", value=None)

    df_from = datetime.combine(date_from, time.min) if date_from else None
    df_to = datetime.combine(date_to, time.max) if date_to else None
    report = analytics_report(scoped, date_from=df_from, date_to=df_to)
    c1, c2, c3 = st.columns(3)
    c1.metric("Всего заявок", report["total"])
    c2.metric("Среднее время решения, ч", report["avg_resolution_hours"])
    c3.metric("Открытых заявок, %", report["open_rate"])

    st.subheader("По статусам")
    if report["by_status"]:
        d = pd.DataFrame(list(report["by_status"].items()),
                         columns=["Статус", "Количество"]).set_index("Статус")
        st.bar_chart(d)
    else:
        st.info("Нет данных")

    st.subheader("По приоритетам")
    if report["by_priority"]:
        d = pd.DataFrame(list(report["by_priority"].items()),
                         columns=["Приоритет", "Количество"]).set_index("Приоритет")
        st.bar_chart(d)
    else:
        st.info("Нет данных")

    st.subheader("По категориям")
    if report["by_category"]:
        st.dataframe(pd.DataFrame(list(report["by_category"].items()),
                                  columns=["Категория", "Количество"]))
    else:
        st.info("Нет данных")

    st.subheader("Динамика по дням")
    if report["per_day"]:
        d = pd.DataFrame(list(report["per_day"].items()),
                         columns=["Дата", "Количество"]).set_index("Дата")
        st.line_chart(d)
    else:
        st.info("Нет данных")

    st.subheader("Нагрузка агентов")
    if report["agent_performance"]:
        st.dataframe(pd.DataFrame(list(report["agent_performance"].items()),
                                  columns=["Агент (ID)", "Решено"]))
    else:
        st.info("Нет данных")
    

    st.subheader("Очередь активных заявок")
    queue = build_queue(scoped)
    if not queue:
        st.info("Активных заявок нет.")
    else:
        st.dataframe([
            {"ID": t.id, "Тема": t.title, "Приоритет": t.priority,
             "Статус": t.status}
            for t in queue
        ])

    st.download_button("Экспорт отчёта (CSV)",
                       analytics_report_to_csv(report),
                       file_name="analytics.csv", mime="text/csv")


def journal_page(repo):
    st.header("Журнал действий")
    col1, col2, col3, col4 = st.columns(4)
    action_type = col1.text_input("Тип действия")
    entity_type = col2.text_input("Объект")
    entity_id_str = col3.text_input("ID объекта")
    user_id_str = col4.text_input("ID пользователя")
    date_from = st.date_input("С даты", value=None)

    entity_id = int(entity_id_str) if entity_id_str.strip().isdigit() else None
    user_id = int(user_id_str) if user_id_str.strip().isdigit() else None

    actions = list_actions(
        repo,
        action_type=action_type.strip() or None,
        entity_type=entity_type.strip() or None,
        entity_id=entity_id,
        user_id=user_id,
        date_from=date_from.isoformat() if date_from else None,
    )

    st.caption(f"Записей: {len(actions)}")
    if not actions:
        st.info("Записей в журнале нет.")
        return

    st.dataframe([{"ID": a.id, "Время": a.timestamp, "Действие": a.action_type,
                   "Объект": a.entity_type, "ID объекта": a.entity_id,
                   "Результат": a.result, "Пользователь": a.user_id}
                  for a in actions])
    st.download_button("Экспорт журнала (CSV)", actions_to_csv(actions),
                       file_name="journal.csv", mime="text/csv")


def bulk_page(repo, viewer):
    st.header("Массовые операции")
    tickets = search_tickets(repo, viewer=viewer)
    if not tickets:
        st.info("Нет доступных заявок.")
        return

    ids = st.multiselect(
        "Выберите заявки",
        options=[t.id for t in tickets],
        format_func=lambda tid: next(
            (f"#{t.id} {t.title} [{t.status}]" for t in tickets if t.id == tid),
            str(tid)),
    )
    st.caption(f"Выбрано: {len(ids)}")
    if not ids:
        return

    op = st.selectbox("Операция",
                      ["Взять в работу", "Закрыть", "Изменить приоритет"])

    if op == "Взять в работу":
        if not has_permission(viewer.role, "ticket.assign"):
            st.error("Нет прав на назначение заявок")
            return
        agents = [u for u in list_users(repo)
                  if u.role in ("agent", "admin") and not u.is_blocked]
        if not agents:
            st.info("Нет доступных агентов")
            return
        agent = st.selectbox("Агент", agents,
                             format_func=lambda u: f"{u.id}: {u.name}")
        confirm = st.checkbox("Подтвердить операцию")
        if st.button("Применить", key="bulk_apply_assign"):
            if not confirm:
                st.warning("Отметьте чекбокс подтверждения")
            else:
                result = bulk_assign_tickets(repo, ids, agent.id, actor=viewer)
                st.success(f"Успешно: {len(result['ok'])}, "
                           f"ошибок: {len(result['failed'])}")
                for f in result["failed"]:
                    st.warning(f"#{f['id']}: {f['error']}")
                st.rerun()

    elif op == "Закрыть":
        if not has_permission(viewer.role, "ticket.close"):
            st.error("Нет прав на закрытие заявок")
            return
        confirm = st.checkbox("Подтвердить операцию")
        if st.button("Применить", key="bulk_apply_close"):
            if not confirm:
                st.warning("Отметьте чекбокс подтверждения")
            else:
                result = bulk_close_tickets(repo, ids, actor=viewer)
                st.success(f"Успешно: {len(result['ok'])}, "
                           f"ошибок: {len(result['failed'])}")
                for f in result["failed"]:
                    st.warning(f"#{f['id']}: {f['error']}")
                st.rerun()

    else:  # priority
        if not has_permission(viewer.role, "ticket.update_any"):
            st.error("Нет прав на изменение заявок")
            return
        priority = st.selectbox("Новый приоритет", ["low", "medium", "high"])
        confirm = st.checkbox("Подтвердить операцию")
        if st.button("Применить", key="bulk_apply_priority"):
            if not confirm:
                st.warning("Отметьте чекбокс подтверждения")
            else:
                result = bulk_change_priority(repo, ids, priority, actor=viewer)
                st.success(f"Успешно: {len(result['ok'])}, "
                           f"ошибок: {len(result['failed'])}")
                for f in result["failed"]:
                    st.warning(f"#{f['id']}: {f['error']}")
                st.rerun()


def import_page(repo, viewer):
    st.header("Импорт заявок из CSV")
    st.caption("Ожидаемые колонки: title, description, author_id, "
               "category (опционально), priority (опционально).")

    uploaded = st.file_uploader("CSV файл", type=["csv"])
    if uploaded is None:
        return

    try:
        text = uploaded.getvalue().decode("utf-8-sig")
    except UnicodeDecodeError:
        st.error("Файл не в кодировке UTF-8")
        return

    preview = preview_tickets_import(repo, text)
    if not preview["ok"]:
        st.error(preview["error"])
        return

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Всего строк", preview["total"])
    c2.metric("К импорту", preview["valid_count"])
    c3.metric("Ошибок", preview["error_count"])
    c4.metric("Дубликатов", preview["duplicate_count"])

    if preview["valid"]:
        st.subheader("Предпросмотр — будут импортированы")
        st.dataframe([{k: v for k, v in row.items() if k != "row"}
                      for row in preview["valid"]])

    if preview["errors"]:
        st.subheader("Ошибки (строки будут пропущены)")
        st.dataframe(preview["errors"])

    if preview["duplicates"]:
        st.subheader("Дубликаты (строки будут пропущены)")
        st.dataframe(preview["duplicates"])

    if preview["valid_count"] == 0:
        st.info("Нет строк для импорта.")
        return

    confirm = st.checkbox("Подтвердить импорт")
    if st.button("Импортировать", key="import_apply"):
        if not confirm:
            st.warning("Отметьте чекбокс подтверждения")
        else:
            result = apply_tickets_import(repo, preview["valid"], actor=viewer)
            st.success(f"Импортировано: {result['created']}")
            if result["errors"]:
                st.error(f"Ошибок при импорте: {len(result['errors'])}")
                st.dataframe(result["errors"])
            st.rerun()


def backups_page(repo, viewer):
    st.header("Резервные копии")

    if st.button("Создать резервную копию"):
        try:
            result = create_backup(repo, actor=viewer)
            st.success(f"Копия создана: {Path(result['path']).name} "
                       f"({result['size']} байт)")
            st.rerun()
        except PermissionError as e:
            st.error(str(e))

    backups = list_backups()
    if not backups:
        st.info("Резервных копий нет.")
        return

    st.caption(f"Всего копий: {len(backups)}")
    st.dataframe([{"Имя": b["name"], "Изменён": b["modified"],
                   "Размер": b["size"]} for b in backups])

    names = [b["name"] for b in backups]
    selected_name = st.selectbox("Выберите копию", names)
    selected = next(b for b in backups if b["name"] == selected_name)

    ok, msg = verify_backup(selected["path"])
    if ok:
        st.success("Файл копии корректен")
    else:
        st.error(f"Файл копии некорректен: {msg}")

    confirm = st.checkbox("Подтвердить восстановление",
                          key=f"confirm_restore_{selected_name}")
    if st.button("Восстановить", key=f"restore_{selected_name}"):
        if not ok:
            st.error("Восстановление невозможно: файл повреждён")
        elif not confirm:
            st.warning("Отметьте чекбокс подтверждения")
        else:
            try:
                result = restore_backup(repo, selected["path"], actor=viewer)
                st.success(f"Восстановлено из {selected_name}. "
                           f"Создана страховая копия: "
                           f"{Path(result['safety_backup']).name}")
                st.rerun()
            except (ValueError, PermissionError) as e:
                st.error(str(e))


def archive_page(repo, viewer):
    st.header("Архив заявок")
    users = list_users(repo)

    col1, col2, col3 = st.columns(3)
    category = col1.text_input("Категория")
    priority = col2.selectbox("Приоритет", ["Все", "low", "medium", "high"])
    author = col3.selectbox("Автор", ["Все"] + [u.id for u in users],
                            format_func=lambda x: "Все" if x == "Все"
                            else next((u.name for u in users if u.id == x), str(x)))

    filters = {"status": "archived"}
    if category.strip():
        filters["category"] = category.strip()
    if priority != "Все":
        filters["priority"] = priority
    if author != "Все":
        filters["author_id"] = author

    tickets = search_tickets(repo, viewer=viewer, include_archived=True, **filters)
    st.caption(f"Найдено: {len(tickets)}")

    if not tickets:
        st.info("Архивных заявок нет.")
        return

    st.dataframe([
        {"ID": t.id, "Тема": t.title, "Статус": t.status,
         "Приоритет": t.priority, "Категория": t.category,
         "Автор": t.author_id, "Архивирована": t.archived_at}
        for t in tickets
    ])

    selected_id = st.selectbox("Выберите заявку", [t.id for t in tickets])
    ticket = next(t for t in tickets if t.id == selected_id)

    st.write(f"**Тема:** {ticket.title}")
    st.write(f"**Описание:** {ticket.description}")
    st.write(f"**Архивирована:** {ticket.archived_at}")

    confirm = st.checkbox("Подтвердить восстановление",
                          key=f"confirm_restore_archive_{ticket.id}")
    if st.button("Восстановить", key=f"restore_archive_{ticket.id}"):
        if not confirm:
            st.warning("Отметьте чекбокс подтверждения")
        else:
            try:
                restore_ticket(repo, ticket.id, actor=viewer)
                st.success("Заявка восстановлена")
                st.rerun()
            except (ValueError, PermissionError) as e:
                st.error(str(e))


if __name__ == "__main__":
    main()
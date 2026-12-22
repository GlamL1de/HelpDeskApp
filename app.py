import streamlit as st
from pathlib import Path

from storage.repository import Repository
from modules.user_service import register_user, list_users, update_user, delete_user
from modules.ticket_service import (
    create_ticket, assign_ticket, resolve_ticket, close_ticket,
    archive_ticket, update_ticket, search_tickets
)
from modules.comment_service import add_comment, get_ticket_comments, delete_comment
from modules.report_service import status_summary, priority_summary, build_queue, agent_load

DATA_FILE = Path("storage/data.json")


def get_repo():
    return Repository(DATA_FILE)


def main():
    st.set_page_config(page_title="HelpDesk Mini", layout="wide")
    repo = get_repo()
    st.sidebar.title("HelpDesk Mini")
    page = st.sidebar.radio("Раздел", ["Заявки", "Пользователи", "Отчёты"])
    if page == "Заявки":
        tickets_page(repo)
    elif page == "Пользователи":
        users_page(repo)
    else:
        reports_page(repo)


def tickets_page(repo):
    st.header("Заявки")
    users = list_users(repo)
    if not users:
        st.warning("Сначала создайте пользователя во вкладке «Пользователи».")
        return

    col1, col2, col3 = st.columns(3)
    status = col1.selectbox("Статус", ["Все", "new", "in_progress", "resolved", "closed", "archived"])
    priority = col2.selectbox("Приоритет", ["Все", "low", "medium", "high"])
    query = col3.text_input("Поиск по теме/описанию")

    filters = {}
    if status != "Все":
        filters["status"] = status
    if priority != "Все":
        filters["priority"] = priority
    if query.strip():
        filters["query"] = query.strip()

    tickets = search_tickets(repo, **filters)

    if not tickets:
        st.info("Заявок не найдено.")
    else:
        st.dataframe([
            {"ID": t.id, "Тема": t.title, "Статус": t.status,
             "Приоритет": t.priority, "Категория": t.category,
             "Автор": t.author_id, "Исполнитель": t.assignee_id}
            for t in tickets
        ])

    with st.expander("Создать заявку"):
        with st.form("create_ticket"):
            author = st.selectbox("Автор", users, format_func=lambda u: f"{u.id}: {u.name} ({u.role})")
            title = st.text_input("Тема")
            description = st.text_area("Описание")
            category = st.text_input("Категория", value="general")
            pr = st.selectbox("Приоритет", ["low", "medium", "high"], index=1)
            if st.form_submit_button("Создать"):
                try:
                    t = create_ticket(repo, author.id, title, description, category, pr)
                    st.success(f"Заявка #{t.id} создана")
                    st.rerun()
                except ValueError as e:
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

    if ticket.status == "new":
        agents = [u for u in users if u.role in ("agent", "admin")]
        if agents:
            agent = cols[0].selectbox("Агент", agents,
                                      format_func=lambda u: f"{u.id}: {u.name}",
                                      key=f"agent_{ticket.id}")
            if cols[0].button("Взять в работу", key=f"assign_{ticket.id}"):
                try:
                    assign_ticket(repo, ticket.id, agent.id)
                    st.success("Заявка взята в работу")
                    st.rerun()
                except ValueError as e:
                    st.error(str(e))
        else:
            st.info("Нет агентов. Создайте пользователя с ролью agent или admin.")

    if ticket.status == "in_progress":
        with st.form(f"resolve_{ticket.id}"):
            resolution = st.text_area("Текст решения")
            if st.form_submit_button("Решить"):
                try:
                    resolve_ticket(repo, ticket.id, ticket.assignee_id, resolution)
                    st.success("Заявка решена")
                    st.rerun()
                except ValueError as e:
                    st.error(str(e))

    if ticket.status == "resolved":
        if cols[1].button("Закрыть", key=f"close_{ticket.id}"):
            try:
                close_ticket(repo, ticket.id)
                st.success("Заявка закрыта")
                st.rerun()
            except ValueError as e:
                st.error(str(e))

    if ticket.status == "closed":
        if cols[2].button("Архивировать", key=f"archive_{ticket.id}"):
            try:
                archive_ticket(repo, ticket.id)
                st.success("Заявка архивирована")
                st.rerun()
            except ValueError as e:
                st.error(str(e))

    if ticket.status not in ("closed", "archived"):
        with st.expander("Редактировать заявку"):
            with st.form(f"edit_{ticket.id}"):
                new_title = st.text_input("Тема", value=ticket.title)
                new_desc = st.text_area("Описание", value=ticket.description)
                new_cat = st.text_input("Категория", value=ticket.category)
                priorities = ["low", "medium", "high"]
                new_pri = st.selectbox("Приоритет", priorities, index=priorities.index(ticket.priority))
                if st.form_submit_button("Сохранить"):
                    try:
                        update_ticket(repo, ticket.id, title=new_title,
                                      description=new_desc, category=new_cat, priority=new_pri)
                        st.success("Сохранено")
                        st.rerun()
                    except ValueError as e:
                        st.error(str(e))

    st.subheader("Комментарии")
    comments = get_ticket_comments(repo, ticket.id)
    if not comments:
        st.info("Комментариев пока нет.")
    for c in comments:
        st.write(f"**{c.author_id}** ({c.created_at}): {c.text}")
        if ticket.status not in ("closed", "archived"):
            if st.button("Удалить", key=f"delc_{c.id}"):
                try:
                    delete_comment(repo, c.id)
                    st.success("Комментарий удалён")
                    st.rerun()
                except ValueError as e:
                    st.error(str(e))

    if ticket.status not in ("closed", "archived"):
        with st.form(f"comment_{ticket.id}"):
            author = st.selectbox("Автор", users,
                                  format_func=lambda u: f"{u.id}: {u.name}",
                                  key=f"comment_author_{ticket.id}")
            text = st.text_area("Новый комментарий")
            if st.form_submit_button("Добавить комментарий"):
                try:
                    add_comment(repo, ticket.id, author.id, text)
                    st.success("Комментарий добавлен")
                    st.rerun()
                except ValueError as e:
                    st.error(str(e))


def users_page(repo):
    st.header("Пользователи")
    users = list_users(repo)

    if users:
        st.dataframe([{"ID": u.id, "Имя": u.name, "Email": u.email, "Роль": u.role} for u in users])
    else:
        st.info("Пользователей нет.")

    with st.expander("Создать пользователя"):
        with st.form("create_user"):
            name = st.text_input("Имя")
            email = st.text_input("Email")
            role = st.selectbox("Роль", ["client", "agent", "admin"])
            if st.form_submit_button("Создать"):
                try:
                    u = register_user(repo, name, email, role)
                    st.success(f"Пользователь #{u.id} создан")
                    st.rerun()
                except ValueError as e:
                    st.error(str(e))

    if not users:
        return

    selected = st.selectbox("Выберите пользователя", users,
                            format_func=lambda u: f"{u.id}: {u.name} ({u.role})")

    with st.form(f"edit_user_{selected.id}"):
        name = st.text_input("Имя", value=selected.name)
        email = st.text_input("Email", value=selected.email)
        roles = ["client", "agent", "admin"]
        role = st.selectbox("Роль", roles, index=roles.index(selected.role))
        if st.form_submit_button("Сохранить"):
            try:
                update_user(repo, selected.id, name=name, email=email, role=role)
                st.success("Сохранено")
                st.rerun()
            except ValueError as e:
                st.error(str(e))

    if st.button("Удалить пользователя"):
        try:
            delete_user(repo, selected.id)
            st.success("Пользователь удалён")
            st.rerun()
        except ValueError as e:
            st.error(str(e))


def reports_page(repo):
    st.header("Отчёты")
    st.subheader("По статусам")
    st.json(status_summary(repo))
    st.subheader("По приоритетам")
    st.json(priority_summary(repo))
    st.subheader("Нагрузка агентов")
    st.json(agent_load(repo))
    st.subheader("Очередь активных заявок")
    queue = build_queue(repo)
    if not queue:
        st.info("Активных заявок нет.")
    else:
        st.dataframe([
            {"ID": t.id, "Тема": t.title, "Приоритет": t.priority, "Статус": t.status}
            for t in queue
        ])


if __name__ == "__main__":
    main()
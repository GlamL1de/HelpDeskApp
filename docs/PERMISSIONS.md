# Матрица прав доступа

## Роли

- **client** — пользователь, создаёт заявки, видит свои
- **agent** — агент поддержки, работает с назначенными заявками
- **admin** — администратор, полный доступ, управление пользователями

## Права

| Право | client | agent | admin |
|-------|:------:|:-----:|:-----:|
| ticket.create | ✓ | ✓ | ✓ |
| ticket.read_own | ✓ | ✓ | ✓ |
| ticket.read_assigned | — | ✓ | ✓ |
| ticket.read_all | — | — | ✓ |
| ticket.update_own | ✓ | ✓ | ✓ |
| ticket.update_any | — | ✓ | ✓ |
| ticket.assign | — | ✓ | ✓ |
| ticket.resolve | — | ✓ | ✓ |
| ticket.close | — | ✓ | ✓ |
| ticket.archive | — | — | ✓ |
| ticket.comment | ✓ | ✓ | ✓ |
| user.edit_own | ✓ | ✓ | ✓ |
| user.password_own | ✓ | ✓ | ✓ |
| user.manage | — | — | ✓ |
| user.block | — | — | ✓ |
| user.change_role | — | — | ✓ |
| user.read_all | — | — | ✓ |
| analytics.view | — | ✓ | ✓ |
| journal.view | — | — | ✓ |
| notifications.own | ✓ | ✓ | ✓ |
| export.tickets_own | ✓ | — | — |
| export.tickets_assigned | — | ✓ | — |
| export.tickets_all | — | — | ✓ |
| ticket.restore | — | — | ✓ |

## Персонализация

- **client** видит только свои заявки (`author_id == id`)
- **agent** видит свои заявки + назначенные ему + новые неназначенные
- **admin** видит все

## Защита

- Нельзя заблокировать последнего активного администратора
- Нельзя понизить роль последнего активного администратора
- Нельзя удалить последнего активного администратора

## Проверка на сервере

Все права проверяются через `modules/rbac.py: require_permission`.
В UI дополнительно скрываются недоступные разделы и кнопки, но это лишь UX —
окончательная проверка всегда в бизнес-логике.
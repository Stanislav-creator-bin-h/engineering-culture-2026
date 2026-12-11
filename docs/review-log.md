# Журнал рев'ю

## ЛР3

- https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/3
  Запасний PR курсу: знайдено помилку в зрізі пагінації `items[offset:limit]` замість `items[offset : offset + limit]`, відсутність перевірки від'ємних `limit`/`offset` та зайвий повторний виклик `storage.list_all()`.
- https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/4
  Запасний PR курсу: знайдено затирання `created_at` через обчислення `datetime.now(UTC)` у сигнатурі за замовчуванням, створення нового запису замість `404` для відсутнього `id` та використання `ItemCreate` замість моделі часткового оновлення.

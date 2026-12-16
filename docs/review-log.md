# Журнал рев'ю

## ЛР3

Під час перевірки 16 грудня 2026 року issue «Ротація рев'ю 2026» у
репозиторії курсу не знайдено. Тому використано запасні PR #3 і #4,
передбачені умовою ЛР3. Нижче зафіксовані фактично опубліковані коментарі.

- https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/3
  Запасний PR курсу: знайдено помилку в зрізі пагінації `items[offset:limit]` замість `items[offset : offset + limit]`, відсутність перевірки від'ємних `limit`/`offset` та зайвий повторний виклик `storage.list_all()`.
- https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/4
  Запасний PR курсу: знайдено затирання `created_at` через обчислення `datetime.now(UTC)` у сигнатурі за замовчуванням, створення нового запису замість `404` для відсутнього `id` та використання `ItemCreate` замість моделі часткового оновлення.

## Перевірка опублікованих коментарів, 14 грудня 2026 року

Через публічний GitHub API підтверджено по три власні опубліковані
inline-коментарі від `Stanislav-creator-bin-h` у кожному PR. Вони не є
відповідями у чужих обговореннях. Усі коментарі розміщені у `src/app/main.py`
біля відповідних рядків і починаються з `blocker:` або `suggestion:`.
Для формулювання чернеток використано AI-асистента.

### PR #3

- [Зріз пагінації](https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/3#discussion_r4916722243),
  `src/app/main.py:27`.
- [Валідація limit та offset](https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/3#discussion_r4916609946),
  `src/app/main.py:22`.
- [Повторне читання сховища](https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/3#discussion_r4916613639),
  `src/app/main.py:28`.

### PR #4

- [Відсутній id має повертати 404](https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/4#discussion_r4916640582),
  `src/app/main.py:57`.
- [Окрема модель часткового оновлення](https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/4#discussion_r4916645589),
  `src/app/main.py:54`.
- [Збереження created_at](https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/4#discussion_r4916648799),
  `src/app/main.py:43`.

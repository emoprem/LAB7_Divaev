# Отчёт о покрытии тестами проекта LoveConnect

Для автоматического тестирования используется **pytest** + **pytest-flask** (допускается условием наряду с unittest). Тесты расположены в папке `tests/`. Запуск:

```bash
docker compose -p loveconnect exec web pytest -v
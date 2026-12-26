# Goonfernus — GitHub Pages + Deadlock Mod Manager Source

Готовый статический сайт и нативный Custom Mod Source для **Deadlock Mod Manager (DMM)**.

## Быстрый запуск (5 минут)

1. **Создай публичный репозиторий на GitHub**, например `goonfernus`.
2. **Добавь скриншоты в папку `media/`:**
   * Главная обложка: `media/cover.png` (или `.jpg`/`.webp`, до 2 МБ).
   * Скриншоты: `media/shot_01_select.jpg`, `media/shot_02_ingame.jpg`, `media/shot_03_cumdash.jpg`, `media/shot_04_ult.jpg` и т.д. (DMM подгружает первые 4 картинки из списка, а на самой странице покажутся все).
3. **Запусти скрипт настройки** (подставит твой GitHub, посчитает SHA-256 и размер `goonfernus2.vpk`, обновит список скриншотов):
   ```powershell
   python update_release.py --user ТВОЙ_GITHUB_НИК --repo goonfernus --tag v1.0.0
   ```
4. **Залей содержимое папки `goonfernus-pages` в репозиторий GitHub** и включи **Settings → Pages → Deploy from a branch (`main` / `/root`)**.
5. **Создай GitHub Release** с тегом `v1.0.0` и прикрепи туда файл `goonfernus2/goonfernus2.vpk`.
6. **Готово!** Отправляй друзьям ссылку `https://<твой-ник>.github.io/goonfernus/` — там есть кнопка **Install with DMM (1-Click)**, которая сама подключит сорс и установит мод.

## Обновление мода
Когда пересоберёшь `goonfernus2.vpk`:
1. Запусти `python update_release.py --user ТВОЙ_НИК --repo goonfernus --tag v1.0.1 --changelog "Что исправлено"`.
2. Залей `goonfernus2.vpk` в новый GitHub Release `v1.0.1`.
3. Запушь обновлённые JSON в `main` — у друзей в DMM появится кнопка обновления.

Кнопка Download VPK на сайте всегда ведёт на последний релиз (`releases/latest/download/goonfernus2.vpk`), поэтому имя файла в релизе не менять.

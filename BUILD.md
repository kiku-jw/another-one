# Сборка «Ещё одну?»

Для просмотра достаточно MP4. Для редактирования в Blender достаточно файла со сценой из [релиза](https://github.com/kiku-jw/another-one/releases/latest).

Ниже приведены команды для сборки из исходников в чистой копии проекта. Они перезаписывают созданные ранее промежуточные файлы. Сохраните ручные правки сцены отдельно.

Проверенная среда — macOS на Apple Silicon, Blender 5.1.2 в Applications, Metal, zsh, Python 3.11, Node.js 22, FFmpeg и FFprobe 7.1 с libx264. Скрипты рендера используют Metal. Для другого графического процессора можно открыть сцену в Blender и выбрать устройство вручную.

## Пробные кадры

Выполните команды из корня проекта. Для первого запуска нужны интернет и несколько гигабайт свободного места.

```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/paint.py
src/go film
OUT=test W=640 SAMPLES=4 src/show 105 211 425 885
```

Откройте PNG в `work/test`. В `work/scene.blend` уже есть анимация и камера. Если вы изменили рисунок или траекторию кисти, снова выполните `python src/paint.py` и `src/go film`.

## Звук

```sh
python music/fetch_samples.py
(cd music && python score.py)
python audio/foley/render.py
python audio/foley/checks.py
python src/mix.py
```

Первая команда загружает около 92 МиБ отдельных нот из зафиксированной редакции VSCO 2 CE и проверяет SHA-256. Для этой партитуры самплер использует 77 из 80 файлов. Файл `voices/dialogue.flac` содержит 12 реплик. Итоговый звук в `audio/master/Mix-RU.wav` начинается в первом кадре.

Чтобы собрать автономную сцену, упакуйте пять дорожек и изображения и откройте результат для проверки.

```sh
B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" -b --factory-startup work/scene.blend -t 3 --python-exit-code 1 --python src/package.py
"$B" -b --factory-startup delivery/Another-One.blend -t 3 --python-exit-code 1 --python src/check_package.py
```

Для распространения своей копии проверьте встроенные пути к файлам в Blender. Они могут содержать имена локальных каталогов.

## Все 1 056 кадров и монтаж

В готовом фильме слева от открытки появляется начало стиха [Эфесянам 4:32](https://wol.jw.org/ru/wol/dx/r2/lp-u/1001100049/29420) в переводе «Новый мир». В исходниках по умолчанию выводится ссылка на стих. Чтобы добавить текст, перед запуском `titles/verse.command` создайте локальный файл `titles/verse.local.json`. В массиве `lines` укажите до четырёх коротких строк. Файл исключён из Git.

```json
{"lines": ["Первая строка", "Вторая строка"]}
```

```sh
(cd titles && npm ci)
titles/verse.command
OUT=reel W=832 SAMPLES=2 MINIMUM=2 DIFFUSE=1 BOUNCES=4 ADAPT=.062 BLUR=0 KEEP=1 STEP=1 A=1 B=1056 src/render
python src/finish.py --frames reel
python src/verify.py delivery/Another-One.mp4
```

Кадры Cycles имеют размер 832 × 468. При сборке они увеличиваются до 1280 × 720, а титр накладывается отдельно. В MP4 есть отключаемые субтитры, рядом сохраняется SRT. Переменная `KEEP=1` пропускает готовые кадры. Если вы меняли сцену, уберите её и задайте нужный диапазон через `A` и `B`.

## Заменить голоса без пересчёта картинки

После сведения звука и сборки MP4 выполните следующие команды.

```sh
python src/dubbing.py
python src/redub.py delivery/Another-One.mp4 work/rehearsal.mp4 --lina mute --tim mute
```

Для замены одной роли укажите `--lina my-lina.wav` или `--tim my-tim.wav` и дайте выходному файлу новое имя. Вторая роль сохранится. Для записи нужен WAV длительностью 44 секунды, 48 кГц, моно или стерео. Начало дорожки соответствует началу фильма. Текст и время реплик находятся в `audio/dubbing/lines.csv`. Если меняете слова, обновите субтитры и анимацию губ.

## Ролик о создании

Используйте те же кадры и звук, что и для мультфильма.

```sh
B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" -b --factory-startup work/scene.blend -t 3 --python-exit-code 1 --python src/trajectory.py
src/models
python src/makingmix.py
titles/making.command
python src/making.py
python src/verify.py delivery/Behind-the-scenes.mp4 --making
```

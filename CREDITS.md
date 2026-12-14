# Фильм и материалы

«Ещё одну?» — независимая короткометражка о Лине и Тиме. Персонажи, комната, открытка, движения и музыка созданы для этой истории с помощью кода и ИИ. В фильме нет фрагментов чужих мультфильмов. Источник идеи о доброте и прощении — [Эфесянам 4:32](https://wol.jw.org/ru/wol/dx/r2/lp-u/1001100049/29420).

## Голоса

Для Лины использован голос Xenia, для Тима — Kseniya из [Silero Models](https://github.com/snakers4/silero-models) v5_6_ru. Речь синтезирована локально. При монтаже менялись темп, высота, интонация, паузы и уровни. В репозитории есть одна сведённая дорожка реплик и разметка пауз. Модель и пробные дубли не включены.

Указанная в [файле лицензии Silero](https://github.com/snakers4/silero-models/blob/master/LICENSE) лицензия модели — [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). [Копия условий](voices/Silero-LICENSE.txt). Проект некоммерческий. Прежде чем использовать эти голоса в коммерческой работе, уточните условия у Silero или запишите собственную речь.

## Музыка и шумы

[«Два кита»](music/score.py) — партитура для кларнета, флейты, фагота, струнных, фортепиано, арфы, маримбы и колокольчиков. Звуки отдельных нот взяты из [VS Chamber Orchestra 2 Community Edition](https://versilian-studios.com/vsco-community/). Записи сделали Sam Gossner и Simon Dalzell, подготовку семплов — Elan Hickler / Soundemote. Условия для этих записей — [CC0 1.0](music/samples/LICENSE). [Исходная редакция библиотеки](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e).

Звон баночки, капли, движения и звуки комнаты синтезирует [сценарий звуковых эффектов](audio/foley/render.py).

## Шрифты и инструменты

[Nunito](titles/public/Nunito-OFL.txt) и [Caveat](titles/public/Caveat-OFL.txt) поставляются с текстами SIL Open Font License 1.1. Для производства использованы Blender, Python, FFmpeg и [Remotion](https://www.remotion.dev/license).

Лицензии отдельных компонентов относятся к соответствующим материалам. Общая лицензия на распространение фильма и всего кода не предоставлена.

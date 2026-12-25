# Біблія за рік • 2027

[Інтерактивна книжка](Booklet-preview.html) · [Друк А4](Print-A4.pdf) · [Перегляд А5](Reading-A5.pdf) · [Інструкція](Друк.txt)

![Обкладинка](PNG/Cover.png)

Распакуйте архив. В браузере откройте Booklet-preview.html. Для нового чата прикрепите исходный ZIP и вставьте текст Prompt-2027.txt.
Для печати на одинаковой бумаге используйте Print-A4.pdf. Для отдельной плотной обложки используйте Cover.pdf и Inside.pdf. Подробности в Друк.txt.
Для просмотра по месяцам откройте Reading-A5.pdf. В PNG лежат 12 месяцев, обложка и 6 сторон внутренних листов.

Для редактирования сделайте копию папки. Пересборка заменяет результаты в этой копии.
Верстка рассчитана на macOS с Arial Narrow, Helvetica Neue и Avenir Next. Для рендера нужен pdftoppm из Poppler.
Проверенные версии Python-пакетов приведены в Source/requirements.txt.
Из корня распакованной папки выполните
python3 -m pip install -r Source/requirements.txt
python3 Source/book.py
python3 Source/preview.py

Источник данных — readings-2027.csv. Скрипт проверяет календарь 2027 года. Для другого года потребуется обновить даты и проверки.
Шаблон просмотра — Source/template.html. Source/inline.html предназначен для встраивания, Booklet-preview.html — для браузера.

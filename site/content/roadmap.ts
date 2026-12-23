// Editorial summaries of open GitHub issues. A reference from a PR is distinct from an open issue.
export const issues = [
  {
    number: 2154, pr: 2155,
    ru: ["Столкновения в Parkour Skill Packs", "Автор взял задачу в работу. Для исправления уже открыт PR. Осталось проверить обычные игровые сценарии и получить повторное ревью."],
    en: ["Parkour Skill Packs collisions", "The author took this on and opened a PR. Standard gameplay checks and another review are still needed."],
  },
  {
    number: 2265,
    ru: ["Проверить подгрузку физики в Хоринисе", "Сравнить маршруты и расход памяти на одной сборке. Проверить плотные сцены, переходы, бой, воду и загрузку сохранения перед включением режима по умолчанию."],
    en: ["Verify physics streaming in Khorinis", "Compare routes and memory use on the same build. Check dense scenes, crossings, combat, water and reloads before enabling the mode by default."],
  },
  {
    number: 2070, help: true,
    ru: ["Убрать рябь в тенях травы", "Без TAA на земле и травинках видна шахматная сетка. Сравнить края тени в движении и при неподвижной камере."],
    en: ["Remove stippling in grass shadows", "A checkerboard pattern appears on grass and ground without TAA. Compare the shadow edges with the camera moving and still."],
  },
  {
    number: 2092,
    ru: ["Сохранить блики на коже", "Отделить блики от рассеянного света. Сравнить лица и соседние материалы до и после изменения и измерить нагрузку на видеокарту."],
    en: ["Preserve skin highlights", "Separate specular highlights from diffuse light. Compare faces and nearby materials before and after the change and measure GPU cost."],
  },
  {
    number: 1571,
    ru: ["Сверить сборку мира на трёх компиляторах", "Собрать иерархию .wcb v7 из одинаковых GLB на MSVC, AppleClang и GCC. Сопоставить результаты по всем пяти секциям."],
    en: ["Compare world builds across three compilers", "Build the .wcb v7 hierarchy from identical GLBs with MSVC, AppleClang and GCC. Compare all five sections."],
  },
  {
    number: 2077, help: true,
    ru: ["Поговорить с NPC по-польски", "Задать свой вопрос через микрофон в польской версии игры. Сверить распознанную фразу, ответ, голос и субтитры. Это игровая проверка для #2073."],
    en: ["Talk to an NPC in Polish", "Ask a free-form question by microphone in the Polish edition. Check the transcript, reply, voice and subtitles. This is the in-game check for #2073."],
  },
  {
    number: 2073,
    ru: ["Поддержать голосовые диалоги на польском", "Общая задача для польского издания. Проверить выбор голоса и язык ответов, затем убедиться, что диалоги на русском работают как прежде."],
    en: ["Support Polish voice conversations", "Umbrella issue for the Polish edition. Check voice selection and response language, then verify the default Russian path still works."],
  },
  {
    number: 2061,
    ru: ["Восстановить запуск vanilla_line на Windows", "Запустить сценарий с игровыми данными и сохранить версию сборки, журналы и результат. Самостоятельный остров уже проверили отдельно."],
    en: ["Restore vanilla_line on Windows", "Run the scenario with game data, then record the build, logs and result. The standalone island has already been checked separately."],
  },
];

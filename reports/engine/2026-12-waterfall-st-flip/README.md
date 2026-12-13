# Водопады и запекание ST-FLIP

## Как работает сейчас

Обновлено 2026-12-13 (Блок A Этапы 1–4 + Блок Б; пилот под башней Ксардаса `NEWWORLD/4,-4,5,-4` собран в staging-папке `~/.local/share/gothic-ai/content-staging/xardas-waterfall`).

- **Что делает (Блок A — рендер и ассеты):**
  - Раздел `"water"` в `materials.json` (`watermaterial.h`, `GpuParams` 80 Б, `L_WaterParams`): `kind` (`sea`/`lake`/`stream`/`swamp`/`waterfall`), `flow`, `flow_speed`, `flow_distort`, `detail_uv_scale`, `soft_edge_cm`, `wave_scale`, `foam_strength`, `roughness`, `absorption`, `refraction`, `opacity`, `curl_warp`, `boil_height_cm`, `foam_scatter`, а также 64-кадровый 16-битный `RGBA16` PNG VAT (`vat`, `vat_scale_cm`, `vat_fps`, `L_WaterVat = 29`, `TextureKind::WaterVat`).
  - Отдельный полупрозрачный проход `Material::Waterfall` после повторного `stashSceneAux` и тумана (`renderer.cpp`): реальный 360° 3D-силуэт из симуляции ST-FLIP (`stflip_bake.py`), 64-кадровый бесшовный VAT + конечные разности нормалей + связь `vatSurge` с пеной (`vertex_process.glsl`, `main.frag`), 3-слойный внутренний параллакс, `sky.irradianceLut` (`L_Irradiance = 28`), Mie/SSS, физическая дневная радуга `mistRainbow`, 68-см 3D-купол кипения чаши (`water_boil.glsl`), локальные зоны намокания `worlds/<МИР>/wet-zones.d/*.json` (`wetzones.h`) и 6-Way Volumetric Lightmaps + Optical-Flow Motion Vectors для PFX (`pfxbucket.*`, `pfx.vert`, `main_pfx_f_orm.frag`, `softDepth` в `particles.d`).
- **Что делает (Блок Б — физика течений):**
  - Запечённое 3D-поле скоростей ST-FLIP `worlds/<МИР>/water-fields.d/*.json` + `*.wvf` (`32×32×32` `int16`, $O(1)$ трилинейная выборка в `common/physics/watervelocityfield.h`, lock-free).
  - В Jolt (`collisionworld_water.cpp`): плавучесть `ApplyBuoyancyImpulse` и демпфирование скорости тел считаются относительно `fluidVel`, добавлен нисходящий поток падающей струи (`airDrag`) и запрет засыпания тела в активном течении (`|fluidVel| >= 0.15 м/с`).
  - В персонаже (`movealgo.cpp`): горизонтальный снос в `Swim`/`Dive` (до `2.2 м/с` с мягким скольжением вдоль скал), `0.45×` по пояс в `InWater` и ускорение струёй в `InAir`/`Falling`.
- **Как выключить:** `[INTERNAL] waterV2=0` или `OPENGOTHIC_WATER_V2=0` (переменная окружения главнее) возвращает штатный путь воды, водопадов и физики без полей скоростей и без зон намокания.
- **Чем проверяется:**
  - Контракт C++: `./OpenGothic/build/opengothic/gothic-water-material-test` (160/160 проверок: UBO 80 Б, `WF_HAS_VAT`, `wet-zones.d`, `water-fields.d` и трилинейная выборка); `gothic-vob-layer-test`.
  - Python-тесты: `scripts/content/water/test_stflip_bake.py` и `test_stflip_cycles.py` (9/9).
  - Игровые парные стенды: `scripts/bench/waterfall-xardas-look.bench` (8 ракурсов + 72-кадровый клип `plunge-motion.mp4`, ON vs OFF) и `scripts/bench/waterfall-xardas-physics.bench` (4.5 с без ввода: дрейф героя `+5.06 м`, ящика `+6.91 м`, бочки `+7.51 м` при ON против `< 5 см` при OFF; [отчёт Блока Б](block-b-physics.md)).
- **Ограничения:** запечённый контент пилота Ксардаса находится в изолированной staging-папке (в боевой `~/.local/share/gothic-ai/content` ещё не публиковался); остальные четыре водопада `NEWWORLD` и горные ручьи — следующие шаги.

---

## Исследование (Этап 1.0, 2026-12-08)

Первая исследовательская заметка по правилу «новое — сначала исследование» перед правкой шейдеров водопадов (Этап 1.1) и запуском симуляции на `dev-ubuntu` (Этап 1.2).

## 1. Как водопад работает в жизни (эталон с числами)

Поток на водопаде высотой 10–40 м (в `NEWWORLD.ZEN` пять водопадов имеют перепад от **10,33 м** до **41,44 м**) физически распадается на четыре зоны с разной оптикой и скоростью:

1. **Кромка срыва (crest / lip):**
   - Подходная скорость воды в ручье/озере 0,5–2,0 м/с; на перегибе толщина слоя падает, скорость резко возрастает.
   - Поверхность ещё гладкая, почти без аэрации: хорошо читается преломление и зеркальный блик неба/солнца (`IOR = 1,333`, `F0 ≈ 0,0204`).
2. **Свободное падение и расщепление об уступы (sheet / cascades):**
   - Ускорение свободного падения $v(h) \approx \sqrt{v_0^2 + 2gh}$: через 5 м падения струя идёт со скоростью ~10 м/с, через 20 м — до ~15–20 м/с (с учётом аэродинамического сопротивления и захвата воздуха).
   - Струя теряет сплошность: через 2–4 м падения воздух разрывает её на вертикальные «косы» (streaks) и пульсирующие сгустки с периодом 0,3–0,8 с.
   - При ударе об уступ скалы часть потока отскакивает под углом, рождает локальную пену и брызги.
   - Оптически: ядро струи непрозрачно-белое за счёт многократного рассеяния в пузырьках (альбедо пены 0,75–0,90, освещается солнцем, небом и тенями), а края струи полупрозрачны и мягко сходят на нет — без «ножевого» реза об скалу.
3. **Водобойная чаша (plunge pool):**
   - В месте падения образуется кипящий белый бурун (высота всплеска 0,5–2,5 м), от которого **радиально** расходится поверхностное течение (1,5–4,0 м/с у воронки → < 0,3 м/с через 8–15 м) и концентрические кольца пены.
4. **Водяная пыль и намокание скал (mist & spray):**
   - Мелкий туман поднимается и сносится ветром на 3–12 м от подножия; лучше всего виден в контровом свете и в тени (как пар в `reports/content/remaster/city-hearth/water-research.md`).
   - Скалы в радиусе 2–6 м от струи постоянно мокрые: альбедо темнеет (коэффициент **0,55–0,70** из-за многократного внутреннего отражения в тонкой плёнке воды), шероховатость падает до **0,10–0,22**.

## 2. Как это решают в играх и офлайн-симуляции (ST-FLIP vs FLIP, flowmap vs VAT)

### 2.1. Офлайн-солвер: ST-FLIP vs классический FLIP (Mantaflow / FLIP Fluids)
- **ST-FLIP** (*Spatiotemporal FLIP for Fast Free-Surface and Two-Phase Simulation With Very Large Time Steps*, SIGGRAPH 2026; открытый аддон для Blender `eric-rolph/st-flip-blender`):
  - Рассматривает частицы как Монте-Карло выборки в 4D пространство-время; снимает жёсткий лимит CFL и допускает шаги времени в **5–10× крупнее** обычного FLIP без разрушения свободной поверхности.
  - Поддерживает **Blender 4.2–5.x**, ускорение **NVIDIA CUDA через CuPy** (целевой бандл CUDA 13 с откатом на CUDA 12) и **синхронный headless-запуск** из CLI:
    ```bash
    blender -b scene.blend --python-expr "import bpy; bpy.ops.stflip.bake()"
    ```
    с доступом к параметрам через Python API `scene.stflip`.
  - **Ловушка `st-flip-blender`:** полигонизация VDB/Paper MCF идёт на CPU и при высокой плотности сетки упирается в RAM/PCIe; поэтому черновые прогоны ведут в *Fast Preview*, а тяжёлую экстракцию поверхности — только на финальном цикле.
- **Почему нельзя запекать «сырой» покадровый меш ST-FLIP в игру:**
  - На каждом кадре marching cubes / VDB меняет число вершин и треугольников. Покадровый кэш (Alembic) на 90 кадров × 30 тыс. треуг. весит сотни МБ на один водопад, не интерполируется плавно и ломает векторы движения TAA.
  - Fluid VAT с переменной топологией (SideFX Labs) крайне плохо зацикливается на бесконечном водопаде: кроссфейд двух полупрозрачных 3D-мешей даёт артефакты Z-буфера и преломления.

### 2.2. Игровой стандарт запекания (Гибрид: поля потока + форма + частицы + опциональный фиксированный VAT)
1. **Огибающий меш струи + Dual-Phase Flowmap (база, обязательна для всех водопадов):**
   - Из установившегося потока ST-FLIP (после 3–4 с прогрева) извлекается усреднённая 3D-поверхность струи с реальной параболой падения и расщеплением об уступы.
   - На UV `[0..1]²` (u — поперёк, v — вдоль потока) запекаются:
     - `flow.rg` — вектор скорости потока `(v_u, v_v)` в UV;
     - `flow.b` — запечённая плотность пены / аэрации;
     - `flow.a` — толщина / маска мягкого края (`0` на рваной кромке у скалы, `1` в ядре).
   - В шейдере тайлящаяся карта нормалей и мелкой пены (с `detail_uv_scale`) семплируется дважды со сдвигом фазы на `0.5`:
     `p0 = fract(t)`, `p1 = fract(t + 0.5)`, `w = abs(2.0 * p0 - 1.0)`.
     Это полностью убирает «конвейерную ленту» и даёт **бесконечную бесшовную петлю**.
   - **Ловушка dual-phase flowmap:** при слишком большой амплитуде сдвига `flow_distort` появляется заметное «дыхание/пульсация» на переходе `w = 0.5`. Лечится умеренным `flow_distort`, добавлением высокочастотного смещения фазы шумом (`phaseNoise`) и контрастным разделением скорости ядра и кромки.
2. **Опциональный 16-bit VAT на фиксированной сетке (только для 1–3 ближайших «героических» водопадов):**
   - Вместо переменной топологии берётся **фиксированная сетка** вдоль огибающей струи (постоянное число вершин, например `1024–2048` вершин), на которую проецируются 64 кадра ST-FLIP (цикл 2–2,5 с с перехлёстом 16 кадров для гладкой сшивки).
   - Хранение `deltaPos + normal` в `64 × 2048` 16-bit = **~1–2 МБ** на водопад (в нашем движке — через SSBO `VatFrames[]`, т.к. `PixmapCodecDDS` не читает несжатые `RGBA16F`).
3. **Частицы (`particles.d`) с флипбуками из ST-FLIP:**
   - Отдельные капли, срыв с гребня, удар об уступы и облако тумана у подножия не моделируются мешем — они выносятся в эмиттеры `particles.d` (координаты пиков диссипации энергии выгружаются скриптом в `vobs.d`), с мягкими частицами `softParticle` и флипбуками 4×4/8×8.

## 3. Аудит нашего движка и машин (по коду и замерам 2026-12-08)

### 3.1. Состояние машин и инструментов
- **`dev-ubuntu` (проверено 2026-12-08 по SSH):**
  - GPU: **NVIDIA GeForce RTX 3090 (24 576 MiB)**, драйвер с **CUDA 13.3 (`nvcc V13.3.73`)**, Python 3.14.4.
  - При включённых игровых сервисах `dev-ubuntu` (перечень и лимиты — вне git, в `~/.config/gothic-ai/AGENTS.local.md`) бюджет свободной VRAM составляет **~6,4 ГиБ** (держим `ΔVRAM ≤ 5,5 ГиБ`) и действует профиль `gq` (**6 vCPU / 12 GiB RAM**).
  - **Пробел:** `blender` на `dev-ubuntu` сейчас **не установлен** (`blender: command not found`). По правилам `AGENTS.md` (`sudo`/`apt` запрещены) для Этапа 1.2 ставим портативный Linux-архив Blender 5.x в пользовательскую папку `~/gothic-ai/blender/` + расширение `st-flip-blender` + CuPy CUDA 13 wheel.
- **Mac (проверено 2026-12-08):** установлен **Blender 5.3.0** (`/Applications/Blender.app`).
- **База v3 и `scripts/content/world/` (обнаруженный пробел!):**
  - В актуальных базах v3 (`~/.cache/gothic-ai/base/<hash>`) каталоги `worlds/` лежат в `<base>/content/worlds/`, а `world_edit.py:resolve_base()` (строка 90) и `world_census.py:resolve_base()` (строка 63) ищут `<base>/worlds/` напрямую. При запуске инструментов без правки нужно явно передавать `--base <base_root>/content` (а на Этапе 1.2 поправить `resolve_base` на поддержку `<path>/content/worlds`).

### 3.2. Пробелы и заслоны движка OpenGothic (проверено по коду)

| Место в коде | Что происходит сейчас | Почему мешает водопадам / рекам | Что делаем в Этапе 1.1 |
|---|---|---|---|
| `OpenGothic/common/graphics/material.cpp:49-52` | Хак `if(alpha==Water && m.name=="OWODWFALL_WATERFALL_01") alpha = Solid;` | Струя Ксардаса идёт в непрозрачный GBuffer без мягкого края и без `taa.reactive` (`reports/render-features/2026-11-10-taa-reactive/README.md:154`) | Убрать хак; классифицировать материалы с секцией `"water": {"kind": "waterfall"}` в отдельный режим водопада |
| `OpenGothic/common/graphics/material.cpp:25-28, 64-67, 72-108` | При `hasFrameAnimation()`, `wave_mode != NONE` или `texture_anim_map_dir != 0` `loadMaterialMaps` не вызывается; для `WATER` не читаются `normal`/`orm` | Нельзя подключить flowmap/normal/orm к водопадам и анимированным рекам | Разрешить `loadMaterialMaps` при наличии секции `"water"` в `materials.json` |
| `OpenGothic/common/graphics/shaders.cpp:740-742`, `OpenGothic/shader/CMakeLists.txt:230,242` | `_orm` (`-DMATERIAL_MAPS`) включается только для `Solid`/`AlphaTest` | Нет пермутаций `main_lnd_w_orm`, `main_obj_w_orm` и шейдера водопада с картами | Добавить пермутации с `-DMATERIAL_MAPS` для воды и водопада |
| `OpenGothic/shader/materials/materials_common.glsl:173`, `drawcommands.cpp:220-221, 273` | `L_Normal`/`L_Orm` привязаны только в `GBUFFER` для `Solid`/`AlphaTest`; анимированные объекты форсируют `_slot` | Карты не доходят до фрагментника воды/водопада | Открыть `L_Normal`/`L_Orm` (и `L_WaterParams` SSBO) в проходах воды и водопада |
| `OpenGothic/common/graphics/drawbuckets.h:144` | `uint32_t padding = 0;` (`sizeof(BucketGpu) == 144`) | Свободные 4 байта в корзине без роста её размера | Занять `padding` под `waterId` (индекс в SSBO `WaterParams[]`) |
| `OpenGothic/common/graphics/renderer.cpp:1103-1139, 1347-1360` | `drawGWater` пишет глубину (`zWrite=true`) и `GBufWaterBit` до `drawFog` и `drawReflections`; `taa.reactive` пишется только в `drawTranslucent` | Мягкокрайний водопад в `drawGWater` ломает глубину тумана, триггерит 100% SSR на прозрачных краях и не пишет `taa.reactive` | **Субпроход водопада внутри `drawTranslucent`** (`zWrite=false`, blend `SrcAlpha/OneMinusSrcAlpha`, `L_SceneClr`, `L_GDepth`, `fogOwnDepth()`, `outReactive`) |
| `OpenGothic/shader/water/gerstner_wave.glsl:17-21` | `const float amplitudeMin = 10;` | Любая вода получает волны ≥ 10 см, даже ручей глубиной 24 см | При `waterId > 0` брать амплитуду из `WaterParams[waterId].waveScale` (допуская `0`) |
| `OpenGothic/common/physics/staticcollision.cpp:100-103` | Все меши `MaterialGroup::WATER && !disable_collision` попадают в `C_Water` | Вертикальные струи `NW_NATURE_LAKE01_WATERFALL_01` (`6_-5`, `7_-3`) сейчас имеют `disable_collision: false`! | Ставить `disable_collision: true` на вертикальные ленты при экспорте + страховка по `kind == waterfall` |
| `OpenGothic/lib/Tempest/Engine/formats/image/pixmapcodecdds.cpp:50-65` | Принимает только `DXT1`/`DXT3`/`DXT5` | Несжатые `RGBA16F` VAT-текстуры напрямую не грузятся | Хранить опциональный VAT в SSBO `VatFrames[]` (упакованные `half2`/`vec4`), а `flow`/`normal`/`orm` — в `DXT5`/`DXT5nm` |

### 3.3. Контракт рендера водопада в `drawTranslucent` (Этап 1.1)
1. **Входы:** `L_Diffuse` (albedo/пена), `L_Normal` (тайлящаяся нормаль струи), `L_Orm` (или отдельный bindless-слот `flowTex` через `WaterParams.flowTex`: `rg` = velocity, `b` = foam, `a` = soft-edge/thickness), `L_SceneClr` (`sceneOpaque`), `L_GDepth` (`sceneDepth`), `L_FogLut`/`L_FogLutMs`/`L_FogOcc`, `L_Shadow0`/`L_Shadow1`/`L_VsmPageTbl`/`L_VsmPageAtlas`.
2. **Расчёт пикселя:**
   - Чтение `flow = texture(flowTex, shInp.uv)` (единый UV `[0..1]²` участка).
   - Dual-phase адвекция `detailUv = shInp.uv * params.detailUvScale` со скоростью `flow.rg * params.flowSpeed` и фазовым весом `w`.
   - Смягчение краёв по глубине сцены:
     `sceneDist = behindLinear - ownLinear` (как в `softParticle`, `main.frag:780-786`),
     `edgeFade = smoothstep(0.0, params.softEdgeCm, sceneDist) * flow.a`.
   - Преломление `sceneOpaque` по нормали в полупрозрачных участках (`1 - foam`), инлайн-отражение неба (ослабленное `indoorSkyVis`) + GGX-блик солнца с тенью VSM/каскадов, смешивание с освещённой пеной (`foam`), применение `fogOwnDepth()`.
   - Запись `outReactive = vec4(1.0, 0, 0, alpha)` — струи больше не «чёрные» на маске реактивности TAA.
3. **Аварийный выключатель:** `OPENGOTHIC_WATER_V2=0` / `[INTERNAL] waterV2=0` возвращает старый путь (включая прежнюю классификацию без новых карт).

## 4. Способ приёмки (Этап 1.1 + 1.2)

- **Приёмка только по клипам (не по стоп-кадрам):** `scripts/bench/taa-reactive-clips.bench` (`rv-5-waterfall`, 1920×1080) + новый стенд `scripts/bench/water-motion-clips.bench` (полдень, закат с контровым бликом, ночь с факелом у мокрой скалы, обход камеры сбоку).
- **Визуальные критерии:**
  1. На `OPENGOTHIC_TAA_REACTIVE_VIEW=1` струя Ксардаса равномерно помечена в маске без чёрных провалов, без мыла и шлейфов при движении камеры.
  2. Мягкое вхождение струи в скалу и чашу (нет жёсткой геометрической кромки), нет «конвейерного» скроллинга и видимой пульсации стыка фаз на клипе `T + 2 с`.
  3. Герой и предметы не ловят плавучесть в вертикальной струе (`C_Water` исключён).
- **Ограничители бюджета:**
  - **RTX 3080 (2560×1440, 60 FPS):** добавка прохода водопада + частиц ≤ **+0,30 мс GPU** (водопад) + **+0,20–0,40 мс GPU** (частицы), CPU ≤ **+0,15 мс**, VRAM пилота ≤ **15–20 МиБ**.
  - **Mac (Apple Silicon / Metal):** dual-phase flowmap + `soft_edge` + `taa.reactive` без `gbufMotion` (сохранение tile memory), лимит частиц −40–50%, без VAT-пре-прохода.

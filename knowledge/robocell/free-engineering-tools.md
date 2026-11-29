# Инженерные инструменты робоячеек
25.11.2026. Исполняемые модули:
- scripts/robocell_core.py: FK, пределы суставов и скорости, TCP на контрольных точках, непрерывная проверка сферических оболочек на линейных joint-сегментах, расписание.
- scripts/robocell_ik.py: численный локальный поиск point+axis поз; не глобальный планировщик.
- scripts/robocell_assets.py: паспорт локальных ассетов, SHA256, происхождение производного меша.
- scripts/robocell_cad.py: CadQuery/OCCT, B-Rep STEP, bbox/solid count/volume, roundtrip по агрегатным данным, статический зазор и Boolean common.
- scripts/robocell_pose_track.py: экспорт FK-поз для визуализаторов, Z-up мм → Y-up м, column-major.
- tests/test_robocell_*.py: синтетические тесты; тест CadQuery пропускается, если библиотека отсутствует.

В текущем контейнере фактически проверены CadQuery 2.8.0 / OCP 7.9.3.1: контрольные STEP 10×20×30 мм, объем 6000 мм³, roundtrip без изменения bbox и объема, зазор 5 мм, пересечение 1800 мм³ и вложение 8 мм³. Реальный робот не проверен. Остальные окружения UNKNOWN.

## Запуск
Python 3.10+, без сети. example-scene.json - синтетическая фикстура, не робот производителя.
```sh
python scripts/robocell_core.py knowledge/robocell/example-scene.json
python scripts/robocell_pose_track.py knowledge/robocell/example-scene.json --fps 20 > poses.json
python scripts/robocell_assets.py project/assets.json --asset-root project
python scripts/robocell_cad.py inspect project/part.step
python scripts/robocell_cad.py roundtrip project/part.step
python scripts/robocell_cad.py clearance project/a.step project/b.step --margin-mm 5
python scripts/robocell_ik.py project/ik-input.json
python -m unittest discover -s tests -p "test_robocell_*.py" -v
```
core exit 1 - численный FAIL, 2 - инженерная достоверность UNKNOWN даже при прохождении отдельных проверок, 3 - ошибка входа. IK exit 0 - кандидат, 2 - нет подтвержденного кандидата, 3 - ошибка. CAD exit 0 - только частная геометрическая проверка; 1 - FAIL, 2 - ошибка. Не трактовать 0 как полную инженерную приемку.

## Формат
robocell-1: units length=mm, angle=rad, time=s. frames: id,parent,origin_mm,rpy_rad (Rz Ry Rx), необязательный joint {id,type revolute/prismatic,axis,limits,max_speed}. Ось локальная после fixed origin. Скорость в рад/с или мм/с. collision_spheres: id,frame,center_mm,radius_mm. clearance_mm; allowed_contacts: pair,reason. tcp: frame,point_mm,axis. waypoints: t_s,q всех суставов,weld_target (frame,point_mm,axis,position_tolerance_mm,angle_tolerance_deg). operations: id,duration_s,resources,after. Для IK initial_state {t_s,q}, targets [{t_s,target}], target как weld_target. Результат IK сохранять отдельной версией и повторно проверять.
robocell-assets-1: assets с id,manufacturer,model,revision,source,usage_rights,asset_kind,coordinate_frame,units,bbox_mm,path,sha256. Для derived_mesh: source_asset_id,conversion_tool. Хранить подтверждение габаритов, массы, моментов, осей и креплений отдельно. Не публиковать закрытые модели.

## Внешние кандидаты
Лицензии первичных LICENSE проверены 25.11.2026; указаны Git blob SHA, не версия установленной программы. Runtime всех внешних кандидатов кроме CadQuery/OCCT UNKNOWN. Не устанавливать без проверки зависимостей, версии и разрешения; лицензии ассетов и коммерческих дополнений отдельно.

| Источник | Польза | Лицензия/sha |
|---|---|---|
| [Tesseract](https://github.com/tesseract-robotics/tesseract) / [Planning](https://github.com/tesseract-robotics/tesseract_planning) | основной motion planner, технологические траектории | Apache-2.0/BSD-2/3 f691ac4996d733e2754b172a4f0d779675b7dc3a |
| [FCL](https://github.com/flexible-collision-library/fcl) | независимые collision/distance queries | BSD 23afe49261d4574bd5aa282a055f28654709158e |
| [COMPAS FAB](https://github.com/compas-dev/compas_fab) | CAD-robotics workflow | MIT 1639c388c0d5ca33a9d18aed0a436fa298127f3a |
| [REACH](https://github.com/ros-industrial/reach) | карты достижимости | Apache-2.0 7a774156a6820befeca5067631b3a50b86481495 |
| [Scikit-Robot](https://github.com/iory/scikit-robot) | IK и оптимизация базы | MIT 76abd0cad488feb849ceea52679998bdf6d704c6 |
| [Noether](https://github.com/ros-industrial/noether) | process paths, не подтверждение сварного шва | Apache-2.0 261eeb9e9f8b2b4b0d119366dda99c6fd7d35c64 |
| [TOPPRA](https://github.com/hungpham2511/toppra) | скорость/ускорение вдоль пути | MIT 1e657f48649ccd2adf202e70dba103d019bcc680 |
| [Ruckig](https://github.com/pantor/ruckig) | ограничение рывков | MIT f550ecf94397f0bc2d97e0c942ade11f968b7f40 |
| [CadQuery](https://github.com/CadQuery/cadquery) | CAD/B-Rep | Apache-2.0 6d3e10842660defd5ce3f2e024a4ca82c70acca8 |
| [build123d](https://github.com/gumyr/build123d) | альтернативная параметрика | Apache-2.0 384cd38681a7a060848e573ab9b97dc0562ebc38 |
| [occt-import-js](https://github.com/kovacsv/occt-import-js) | STEP в браузере | LGPL-2.1 8000a6faacf471c537530805ab29523c7732e11a |
| [three-mesh-bvh](https://github.com/gkjohnson/three-mesh-bvh) | быстрые проверки мешей | MIT 1ef1648d29324453fcd04a27bb8c6e385f6807c8 |
| [glTF Validator](https://github.com/KhronosGroup/glTF-Validator) | контроль формата GLB/glTF | Apache-2.0 d645695673349e3947e8e5ae42332d0ac3164cd7 |
| [glTF Transform](https://github.com/donmccurdy/glTF-Transform) | оптимизация GLB | MIT 066192ec0b90d3f593a83fcb0a694c2055269087 |
| [meshoptimizer](https://github.com/zeux/meshoptimizer) | оптимизация мешей | MIT 468827f4b86ef754465396a9e163db25af406626 |
| [KUKA robot descriptions](https://github.com/kuka-ros/kuka_robot_descriptions) | URDF, сверить точные модели | Apache-2.0 56c8efd693a39183feab67ae762c9b692847d2fd |
| [BlenderProc](https://github.com/DLR-RM/BlenderProc) | рендер одной сцены | GPLv3 94a9ed024d3859793618152ea559a168bbcbb5e2 |
| [OR-Tools](https://github.com/google/or-tools) | оптимизация компоновки/ресурсов | Apache-2.0 faa716304ebe60f0f22a999429635f2a959e51f9 |
| [SimPy](https://simpy.readthedocs.io/) | дискретно-событийный цикл | MIT mirror 3097f3d6eb74876a3a344e1d399c8bcf04fcfc87 |

Модели: eCatalog, KUKA Xpert, сайты производителей, TraceParts, 3Dfindit, Siegmund, GrabCAD и RobotDescriptions. Проверять происхождение, условия и точность каждого ассета. Blender/Poly Haven для рендера, штатный [KUKA Python API](https://help.visualcomponents.com/KUKA/4.10/iiQWorks.Sim/en/Python_API/Overview2.htm) только после проверки целевой версии. Не обещать VCMX без приложения. 
Следующие этапы: подтвердить реальный URDF/CAD и TCP, проверить Tesseract/FCL на контрольных задачах, затем Noether/TOPPRA/Ruckig, OR-Tools/SimPy и рендер из общей сцены. Не устанавливать все аналоги одновременно.

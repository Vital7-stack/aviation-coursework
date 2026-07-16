from aviation.api import AviationAPI
from aviation.models import Aeroplane
from aviation.storage import JSONSaver
from typing import List


def _print_planes(planes: List[Aeroplane], title: str) -> None:
    """Вспомогательная функция для красивого вывода списка самолётов."""
    print(f"\n=== {title} ===")
    if not planes:
        print("Нет данных для отображения.")
        return

    for i, p in enumerate(planes, start=1):
        print(f"{i}. Callsign: {p.callsign}")
        print(f"   Страна: {p.country}")
        # Используем форматирование для читаемости
        print(f"   Скорость: {p.speed:.1f} м/с")
        print(f"   Высота: {p.altitude:.1f} м")
        if p.icao24:
            print(f"   ICAO24: {p.icao24}")
        if p.latitude is not None and p.longitude is not None:
            print(f"   Широта/Долгота: {p.latitude:.4f}, {p.longitude:.4f}")
        print("-" * 30)


def user_interaction() -> None:
    """Основной цикл взаимодействия с пользователем."""
    api = AviationAPI()
    saver = JSONSaver("planes.json")

    while True:
        print("\n=== Авиационный трекер (Курсовая работа) ===")
        print("1. Обновить данные: получить самолёты по стране (API Nominatim + OpenSky)")
        print("2. Показать топ N по скорости")
        print("3. Показать топ N по высоте (используя методы сравнения класса)")
        print("4. Фильтровать по стране регистрации")
        print("5. Показать все сохранённые в JSON самолёты")
        print("6. Удалить самолёт по позывному (callsign)")
        print("0. Выход")

        choice = input("Выберите действие: ").strip()

        if choice == "0":
            print("До свидания! Данные сохранены в planes.json.")
            break

        # --- Действие 1: Загрузка данных из API ---
        if choice == "1":
            country = input("Введите название страны (например, Spain, Germany): ").strip()
            if not country:
                print("❌ Название страны не может быть пустым.")
                continue

            print(f"🔍 Получаем координаты для '{country}'...")
            bbox = api.get_country_bbox(country)

            if bbox is None:
                print(f"⚠️ Страна '{country}' не найдена в Nominatim.")
                continue

            print(f"📍 BoundingBox: {bbox}")
            print("✈️ Получаем данные о самолётах из OpenSky Network...")

            try:
                raw_planes = api.get_aeroplanes_in_bbox(bbox)
                planes = Aeroplane.cast_to_object_list(raw_planes)

                if not planes:
                    print("⚠️ В указанном регионе сейчас нет отслеживаемых самолётов.")
                else:
                    # ВАЖНО: Очищаем хранилище перед новой загрузкой, чтобы не было дублей
                    saver.clear()

                    for p in planes:
                        saver.add_aeroplane(p)

                    print(f"✅ Найдено {len(planes)} самолётов.")
                    print("💾 Данные успешно обновлены и сохранены в planes.json (старые данные удалены).")
            except Exception as e:
                print(f"❌ Произошла ошибка при работе с API: {e}")

        # --- Действие 2: Топ N по скорости ---
        elif choice == "2":
            n_str = input("Сколько самолётов показать в топе по скорости? (N): ").strip()
            try:
                n = int(n_str)
                if n <= 0:
                    raise ValueError
            except ValueError:
                print("❌ N должно быть положительным целым числом.")
                continue

            all_planes = saver.get_all()
            # Сортировка по скорости через key (это корректно и питонично)
            top_n = sorted(all_planes, key=lambda p: p.speed, reverse=True)[:n]
            _print_planes(top_n, f"Топ-{n} самолётов по скорости")

        # --- Действие 3: Топ N по высоте ---
        elif choice == "3":
            n_str = input("Сколько самолётов показать в топе по высоте? (N): ").strip()
            try:
                n = int(n_str)
                if n <= 0:
                    raise ValueError
            except ValueError:
                print("❌ N должно быть положительным целым числом.")
                continue

            all_planes = saver.get_all()

            # ИСПРАВЛЕНИЕ: Используем встроенную sorted без key.
            # Это заставит Python использовать метод __lt__, который мы добавили в класс Aeroplane.
            # Так мы явно демонстрируем выполнение требования курсовой о методах сравнения.
            top_n = sorted(all_planes, reverse=True)[:n]

            _print_planes(top_n, f"Топ-{n} самолётов по высоте")

        # --- Действие 4: Фильтр по стране ---
        elif choice == "4":
            country = input("Страна регистрации для фильтрации (например, United States): ").strip()
            if not country:
                print("❌ Страна не может быть пустой.")
                continue
            filtered = saver.filter_by_country(country)
            _print_planes(filtered, f"Самолёты из страны: {country}")

        # --- Действие 5: Показать всё ---
        elif choice == "5":
            all_planes = saver.get_all()
            _print_planes(all_planes, "Все сохранённые самолёты")

        # --- Действие 6: Удалить по позывному ---
        elif choice == "6":
            callsign = input("Введите позывной (callsign) самолёта для удаления: ").strip()
            if not callsign:
                print("❌ Позывной не может быть пустым.")
                continue
            if saver.delete_aeroplane(callsign):
                print(f"✅ Самолёт с позывным '{callsign}' удалён.")
            else:
                print(f"❌ Самолёт с позывным '{callsign}' не найден в базе.")

        else:
            print("⚠️ Неверный выбор, попробуйте снова (0–6).")


if __name__ == "__main__":
    user_interaction()

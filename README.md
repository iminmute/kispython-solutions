# kispython — решения практических работ

Решения практических заданий из курса https://github.com/true-grue/kispython.

## Состав

- `practice1.py` — введение в Python, ошибки, арифметика, шейдеры, SDF, DandyBot.
- `practice2.py` — PEP 8, особенности языка, однострочники, генераторы, TEA, расстояния Левенштейна/Хэмминга.
- `practice3.py` — модули, процедурная графика, спрайты, галактика Elite, space colonization, фильтр Вороного, воксельный рендер, инфографика (matplotlib).
- `practice3_outputs/` — сгенерированные графики/изображения по практике 3.
- `practice4.py` — ООП, собственная `HashTable`, `struct`, деревья выражений (Visitor), HTML DSL.
- `practice5.py` — исправленные функции (`distance`, `bucketsort`, `binary_search`, `triangle_type`, RLE, `BankAccount`), `raises`, мутационное тестирование.
- `test_practice5.py` — тесты в стиле pytest (параметризация, fixture).
- `practice5_property.py` — property-based тесты (hypothesis при наличии, иначе random fallback).
- `practice6.py` — функциональное программирование, производная, Y-комбинатор, функциональные списки, деревья выражений (dataclasses + `match`), комбинаторы парсинга, Markov.

## Запуск

```bash
py -3 practice1.py
py -3 practice2.py
py -3 practice3.py
py -3 practice4.py
py -3 practice5.py
py -3 test_practice5.py
py -3 practice5_property.py
py -3 practice6.py
```

Для практики 3 требуется `matplotlib` (и `numpy`). Графики сохраняются в `practice3_outputs/`.

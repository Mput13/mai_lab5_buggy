# Лабораторная работа №5

---

## Ошибка 1 — Неверное логическое условие

- **Место:** `models.py`, метод `Player.do_action`, строка 108

- **Симптом:** Игроки почти всегда атакуют гусей вместо того, чтобы делать ставки. Симуляция превращается в постоянные атаки, ставки делаются крайне редко.

- **Как воспроизвести:** Запустить симуляцию командой `python main.py`. В выводе наблюдать преобладание сообщений `RAGE ATTACK` даже при низком уровне паники игроков (`panic_level = 0.0`).

- **Отладка:** 
  1. Установлен breakpoint на строке 108 в файле `models.py`
  2. При остановке в отладчике видно:
     - `self.panic_level = 0.0` (низкий уровень паники)
     - `PLAYER["rage_threshold"] = 0.3`
     - `PLAYER["rage_chance"] = 0.8`
  3. В Evaluate Expression вычислено:
     - `self.panic_level > 0.3` → `False`
     - `random.random() < 0.8` → `True` (с вероятностью 80%)
     - `False or True` → `True` — условие срабатывает!

- **Причина:** Использован оператор `or` вместо `and`. Из-за этого условие выполняется когда срабатывает любое из условий (80% шанс), а должно — только когда оба условия истинны.

- **Исправление:** Заменено `or` на `and`:
  ```python
  if self.panic_level > PLAYER["rage_threshold"] and random.random() < PLAYER["rage_chance"]:
  ```

- **Проверка:** После исправления игроки с низким `panic_level` делают ставки, атаки происходят только при высокой панике.

- **Доказательства:**
  - `screenshots/error1_breakpoint.png` — точка останова на условии
  - `screenshots/error1_variables.png` — значения переменных
  - `screenshots/error1_evaluate.png` — вычисление условия в Evaluate Expression
  - `screenshots/error1_callstack.png` — стек вызовов

---

## Ошибка 2 — Изменение коллекции во время итерации

- **Место:** `casino.py`, метод `_cleanup`, строки 133-144

- **Симптом:** Некоторые игроки-банкроты или мёртвые игроки не удаляются из игры. При наличии двух подряд идущих игроков на удаление — второй пропускается.

- **Как воспроизвести:** Запустить симуляцию `python main.py`. Когда несколько игроков одновременно становятся банкротами, часть из них остаётся в игре и продолжает ходить с нулевым балансом.

- **Отладка:**
  1. Установлен breakpoint на строке 133 (`for p in self.players:`) в методе `_cleanup`
  2. Также установлен breakpoint на строке 135 (`self.players.remove(p)`)
  3. При остановке видно:
     - `len(self.players)` = 5 (например)
     - Несколько игроков с `balance = 0`
  4. При пошаговом выполнении (Step Over):
     - После `remove()` индексы в списке сдвигаются
     - Итератор переходит к следующему индексу, пропуская элемент
  5. После цикла в `self.players` остаются игроки с `balance <= 0`

- **Причина:** При удалении элемента из списка во время итерации `for` внутренний индекс итератора не корректируется. После удаления элемента все последующие элементы сдвигаются на одну позицию влево, но итератор переходит к следующему индексу, пропуская элемент.

- **Исправление:** Сначала собрать элементы на удаление в отдельный список, затем удалить:
  ```python
  def _cleanup(self):
      eliminated_logs = []
      
      to_remove_players = []
      for p in self.players:
          if p.hp <= 0:
              to_remove_players.append((p, "DIED"))
          elif p.balance <= 0:
              to_remove_players.append((p, "WENT BANKRUPT"))
              
      for p, reason in to_remove_players:
          if p in self.players:
              self.players.remove(p)
              eliminated_logs.append(f"ELIMINATION: Player {p.name} {reason}!")

      to_remove_gooses = []
      for g in self.gooses:
          if g.hp <= 0:
              to_remove_gooses.append(g)

      for g in to_remove_gooses:
          if g in self.gooses:
              self.gooses.remove(g)
              eliminated_logs.append(f"ELIMINATION: Goose {g.name} KILLED by angry players!")
              
      return eliminated_logs
  ```

- **Проверка:** После исправления все игроки с `hp <= 0` или `balance <= 0` корректно удаляются из игры.

- **Доказательства:**
  - `screenshots/error2_breakpoint.png` — точка останова на цикле
  - `screenshots/error2_variables.png` — содержимое списка `self.players`
  - `screenshots/error2_skip.png` — демонстрация пропуска элемента
  - `screenshots/error2_callstack.png` — стек вызовов

---

## Ошибка 3 — Ошибка состояния (переменная не сбрасывается)

- **Место:** `casino.py`, метод `process_bet`, строки 50-54

- **Симптом:** После выигрышей уровень паники игрока (`panic_level`) не уменьшается. Игроки постоянно накапливают панику, переходят к рискованным ставкам типа "number" и постоянным атакам, даже если часто выигрывают.

- **Как воспроизвести:** Запустить симуляцию `python main.py`. Наблюдать, что `panic_level` игроков только растёт, даже при выигрышах. Игроки быстро становятся агрессивными.

- **Отладка:**
  1. Установлен breakpoint на строке 54 (`return f"BET: {player.name} WON..."`) в методе `process_bet`
  2. При остановке (когда `win = True`) видно:
     - `player.panic_level` = 0.3 (например)
     - `win` = `True`
     - `winnings` — сумма выигрыша
  3. После Step Over и возврата из функции:
     - `player.panic_level` остаётся 0.3 — **не изменился!**
  4. Сравнение с веткой проигрыша: там `panic_level` увеличивается

- **Причина:** Отсутствует строка, уменьшающая `panic_level` при выигрыше. В конфигурации `PANIC_CHANGES["win"] = -0.2`, но эта логика не применяется.

- **Исправление:** Добавить сброс паники при выигрыше:
  ```python
  if win:
      winnings = payout * amount
      self._update_balance(player, winnings)
      self.bank -= winnings
      player.panic_level = max(0.0, player.panic_level + PANIC_CHANGES["win"])
      return f"BET: {player.name} WON {winnings} (Bet: {bet_type})"
  ```

- **Проверка:** После исправления `panic_level` уменьшается при выигрышах, игроки ведут себя более сбалансированно.

- **Доказательства:**
  - `screenshots/error3_breakpoint.png` — точка останова в ветке выигрыша
  - `screenshots/error3_variables_before.png` — `panic_level` до возврата
  - `screenshots/error3_variables_after.png` — `panic_level` после (не изменился)
  - `screenshots/error3_callstack.png` — стек вызовов

---

## Ошибка 4 — Перепутанные аргументы

- **Место:** `casino.py`, метод `process_attack`, строка 83

- **Симптом:** При атаке WarGoose наносит урон самому себе, а не игроку. Гуси быстро умирают от собственных атак, игроки остаются невредимыми. В логах видно: `"Terminator attacks Terminator for 15 damage!"`.

- **Как воспроизвести:** Запустить симуляцию `python main.py`. Наблюдать сообщения атак, где атакующий и цель — один и тот же гусь. Гуси умирают, HP игроков не уменьшается.

- **Отладка:**
  1. Установлен breakpoint на строке 83 (`msg = goose.attack(goose)`) в методе `process_attack`
  2. При остановке видно:
     - `goose` — объект WarGoose (например, Terminator)
     - `target` — объект Player (например, Lidik)
     - `goose.hp` = 40
  3. Step Into (F7) в метод `attack`:
     - `self` = Terminator (атакующий)
     - `target` = Terminator (должен быть Lidik!)
  4. После выхода из `attack`:
     - `goose.hp` уменьшился на `attack_power`
     - `target.hp` не изменился

- **Причина:** Вместо `goose.attack(target)` написано `goose.attack(goose)`. Гусь передаётся и как атакующий, и как цель атаки.

- **Исправление:** Заменить аргумент:
  ```python
  def process_attack(self, goose, target):
      msg = goose.attack(target)
      target.panic_level = min(1.0, target.panic_level + PANIC_CHANGES["goose_attack"])
      return f"ATTACK: {msg}"
  ```

- **Проверка:** После исправления гуси атакуют игроков, HP игроков уменьшается.

- **Доказательства:**
  - `screenshots/error4_breakpoint.png` — точка останова на вызове `attack`
  - `screenshots/error4_variables.png` — объекты `goose` и `target`
  - `screenshots/error4_step_into.png` — внутри метода `attack` видно неправильную цель
  - `screenshots/error4_callstack.png` — стек вызовов

---

## Ошибка 5 — Ошибка границы цикла (Off-by-One)

- **Место:** `main.py`, строка 81

- **Симптом:** Количество выполненных шагов симуляции отображается на 1 больше реального. Если симуляция выполнила 10 шагов, выводится "Total Steps: 11".

- **Как воспроизвести:** Запустить симуляцию `python main.py`. Посчитать количество строк `=== STEP N ===` в выводе и сравнить с числом в "Total Steps" в конце. Числа не совпадают.

- **Отладка:**
  1. Установлен breakpoint на строке `step += 1` (строка 77)
  2. Установлен breakpoint на строке `print(f"Total Steps: {step}")` (строка 81)
  3. Отслеживание значения `step`:
     - Начало цикла: `step = 1`, выполняется шаг 1
     - Конец итерации: `step += 1` → `step = 2`
     - Следующая итерация: выполняется шаг 2
     - И так далее...
  4. При выходе из цикла (например, все игроки выбыли на шаге 10):
     - `step` уже увеличен до 11
     - Но шаг 11 **не был выполнен**
  5. На breakpoint вывода: `step = 11`, хотя реально было 10 шагов

- **Причина:** Переменная `step` увеличивается в конце каждой итерации. После выхода из цикла `step` указывает на номер следующего шага, который не был выполнен.

- **Исправление:** Вывести `step - 1`:
  ```python
  print(f"Total Steps: {step - 1}")
  ```

- **Проверка:** После исправления выводимое количество шагов совпадает с реальным.

- **Доказательства:**
  - `screenshots/error5_breakpoint_increment.png` — точка останова на `step += 1`
  - `screenshots/error5_breakpoint_output.png` — точка останова на выводе
  - `screenshots/error5_variables.png` — значение `step` в конце
  - `screenshots/error5_console.png` — вывод консоли с расхождением

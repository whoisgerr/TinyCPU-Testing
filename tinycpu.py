HLT, LDA, STA, LDI, ADD, SUB, JMP, JZ, PUSH, POP, CALL, RET = range(12)


class TinyCPU:
    def __init__(self, program):
        if len(program) > 256:
            raise ValueError("Программа не помещается в память")
        self.memory = bytearray(256)
        self.memory[:len(program)] = bytes(program)
        self.pc = 0
        self.a = 0
        self.sp = 0xFF
        self.halted = False
        self.code_size = len(program)

    def fetch(self):
        value = self.memory[self.pc]
        self.pc = (self.pc + 1) & 255
        return value

    def push(self, value):
        # Останавливаемся до того, как стек затрёт программу.
        if self.sp <= self.code_size:
            raise OverflowError("Переполнение стека")
        self.sp -= 1
        self.memory[self.sp] = value

    def pop(self):
        if self.sp == 0xFF:
            raise IndexError("Стек пуст")
        value = self.memory[self.sp]
        self.sp += 1
        return value

    def step(self):
        if self.halted:
            return
        op = self.fetch()
        if op == HLT:
            self.halted = True
        elif op == LDA:
            self.a = self.memory[self.fetch()]
        elif op == STA:
            self.memory[self.fetch()] = self.a
        elif op == LDI:
            self.a = self.fetch()
        elif op == ADD:
            self.a = (self.a + self.memory[self.fetch()]) & 255
        elif op == SUB:
            self.a = (self.a - self.memory[self.fetch()]) & 255
        elif op == JMP:
            self.pc = self.fetch()
        elif op == JZ:
            addr = self.fetch()
            if self.a == 0:
                self.pc = addr
        elif op == PUSH:
            self.push(self.a)
        elif op == POP:
            self.a = self.pop()
        elif op == CALL:
            addr = self.fetch()
            self.push(self.pc)  # Адрес сразу после операнда CALL
            self.pc = addr
        elif op == RET:
            self.pc = self.pop()
        else:
            raise ValueError(f"Неизвестная команда {op}")

    def run(self, limit=10000):
        for _ in range(limit):
            self.step()
            if self.halted:
                return
        raise RuntimeError("Превышено число шагов")


# Для запуска уберите первый знак # и пробел у строк кода одного примера.

# 1. Сложение. Записываем 7 в память и прибавляем к нему 5.
# cpu = TinyCPU([LDI, 7, STA, 30, LDI, 5, ADD, 30, STA, 31, HLT])
# cpu.run()
# print(cpu.memory[31])  # 12

# 2. Счётчик уменьшается на единицу. При нуле JZ переходит к HLT.
# cpu = TinyCPU([LDI, 5, STA, 30, LDA, 30, SUB, 31, STA, 30, JZ, 14, JMP, 4, HLT])
# cpu.memory[31] = 1
# cpu.run()
# print(cpu.memory[30])  # 0

# 3. Последнее число снимается первым. В стеке остаётся 10.
# cpu = TinyCPU([LDI, 10, PUSH, LDI, 20, PUSH, POP, HLT])
# cpu.run()
# print(cpu.a, hex(cpu.sp), cpu.memory[cpu.sp])  # 20 0xfe 10

# 4. Подпрограмма по адресу 13 удваивает A. RET возвращает на 4 и на 10.
# cpu = TinyCPU([LDI, 10, CALL, 13, STA, 40, LDI, 3, CALL, 13, STA, 41, HLT,
#                STA, 50, ADD, 50, RET])
# cpu.run()
# print(cpu.memory[40], cpu.memory[41])  # 20 6

# 5. Сумма от 1 до N. В ячейке 61 хранится сумма, в 62 — единица.
# При N = 0 первый JZ сразу завершает цикл, сумма остаётся нулевой.
# for n in (5, 0):
#     cpu = TinyCPU([LDI, 0, STA, 61, LDA, 60, JZ, 20, ADD, 61, STA, 61,
#                    LDA, 60, SUB, 62, STA, 60, JMP, 4, HLT])
#     cpu.memory[60] = n
#     cpu.memory[62] = 1
#     cpu.run()
#     print(n, cpu.memory[61])  # 5 15, затем 0 0

# 6. CALL вызывает сам себя. Адреса возврата накапливаются без RET.
# Когда следующая запись попадёт в код по адресу 1, сработает проверка.
# cpu = TinyCPU([CALL, 0])
# try:
#     cpu.run()
# except OverflowError as error:
#     print(error, cpu.sp)  # Переполнение стека 2

# 7. Самомодификация. STA заменяет команду HLT по адресу 4 на LDI.
# Следующий байт 42 становится операндом новой команды. Остановка на адресе 6.
# cpu = TinyCPU([LDI, LDI, STA, 4, HLT, 42, HLT])
# cpu.run()
# print(cpu.memory[4], cpu.a)  # 3 42

import unittest
from tinycpu import TinyCPU, HLT, LDI, LDA, STA, ADD, SUB, JMP, JZ, PUSH, POP, CALL, RET


class TestCPU(unittest.TestCase):
    def test_stack_boundary(self):
        cpu = TinyCPU([HLT] * 255)
        with self.assertRaises(OverflowError):
            cpu.push(7)
        self.assertEqual(cpu.sp, 255)
        self.assertEqual(cpu.memory[254], HLT)

    def test_last_free_slot(self):
        cpu = TinyCPU([HLT] * 254)
        cpu.push(7)
        self.assertEqual(cpu.memory[254], 7)
        self.assertEqual(cpu.pop(), 7)

    def test_stack_order(self):
        cpu = TinyCPU([LDI, 3, PUSH, LDI, 9, PUSH, POP, STA, 30, POP, HLT])
        cpu.run()
        self.assertEqual((cpu.memory[30], cpu.a, cpu.sp), (9, 3, 255))

    def test_empty_stack(self):
        with self.assertRaises(IndexError):
            TinyCPU([POP]).run()

    def test_memory_and_wrap(self):
        cpu = TinyCPU([LDI, 1, STA, 255, LDI, 255, ADD, 255, STA, 40,
                       SUB, 255, STA, 41, LDA, 255, HLT])
        cpu.run()
        self.assertEqual((cpu.memory[40], cpu.memory[41], cpu.a), (0, 255, 1))

    def test_conditional_jump(self):
        for value, expected in [(0, 0), (1, 8)]:
            with self.subTest(value=value):
                cpu = TinyCPU([LDI, value, JZ, 6, LDI, 8, HLT])
                cpu.run()
                self.assertEqual(cpu.a, expected)

    def test_call_return(self):
        cpu = TinyCPU([CALL, 3, HLT, LDI, 42, RET])
        cpu.run()
        self.assertEqual((cpu.a, cpu.pc, cpu.sp), (42, 3, 255))

    def test_unknown_opcode(self):
        with self.assertRaisesRegex(ValueError, 'Неизвестная команда'):
            TinyCPU([255]).run()

    def test_loop_limit(self):
        with self.assertRaises(RuntimeError):
            TinyCPU([JMP, 0]).run(limit=5)

    def test_program_size(self):
        TinyCPU([HLT] * 256)
        with self.assertRaises(ValueError):
            TinyCPU([HLT] * 257)

    def test_step_after_halt(self):
        cpu = TinyCPU([HLT, LDI, 5])
        cpu.run()
        cpu.step()
        self.assertEqual((cpu.pc, cpu.a), (1, 0))

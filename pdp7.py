#!/usr/bin/env python3
"""
PDP-7 Emulator
A simple emulator for the DEC PDP-7 computer
"""

class PDP7:
    def __init__(self):
        # PDP-7 has 18-bit words, 8K words of memory (16K bytes)
        self.memory = [0] * 8192  # 8K words

        # Registers
        self.ac = 0      # Accumulator (18 bits)
        self.mq = 0      # Multiplier/Quotient (18 bits)
        self.pc = 0      # Program Counter (13 bits, addresses 0-8191)
        self.mb = 0      # Memory Buffer (18 bits)
        self.ir = 0      # Instruction Register (18 bits)

        # Flags
        self.link = 0    # Link bit for arithmetic

        # I/O devices
        self.console_input = []
        self.console_output = []

        # Instruction set
        self.opcodes = {
            0o00: self.op_and,    # AND
            0o01: self.op_tad,    # Two's complement add
            0o02: self.op_isz,    # Increment and skip if zero
            0o03: self.op_dca,    # Deposit and clear accumulator
            0o04: self.op_jms,    # Jump to subroutine
            0o05: self.op_jmp,    # Jump
            0o06: self.op_iot,    # I/O transfer
            0o07: self.op_opr,    # Operate (microcoded operations)
        }

    def load_program(self, program, start_addr=0):
        """Load a program into memory starting at start_addr"""
        for i, word in enumerate(program):
            if start_addr + i < len(self.memory):
                self.memory[start_addr + i] = word & 0o777777  # 18-bit mask

    def fetch(self):
        """Fetch instruction from memory"""
        if self.pc >= len(self.memory):
            raise RuntimeError(f"PC out of bounds: {self.pc}")
        self.ir = self.memory[self.pc]
        self.pc = (self.pc + 1) & 0o7777  # 13-bit PC

    def decode_execute(self):
        """Decode and execute current instruction"""
        opcode = (self.ir >> 13) & 0o7  # Top 3 bits
        addr = self.ir & 0o7777          # Bottom 13 bits
        indirect = (self.ir >> 12) & 1   # Indirect bit

        if opcode in self.opcodes:
            self.opcodes[opcode](addr, indirect)
        else:
            raise RuntimeError(f"Unknown opcode: {oct(opcode)}")

    def get_effective_address(self, addr, indirect):
        """Calculate effective address with indirect addressing"""
        if indirect:
            addr = self.memory[addr] & 0o7777
        return addr

    # Instruction implementations
    def op_and(self, addr, indirect):
        """AND: AC = AC & M[addr]"""
        ea = self.get_effective_address(addr, indirect)
        self.ac &= self.memory[ea]
        self.ac &= 0o777777  # 18-bit mask

    def op_tad(self, addr, indirect):
        """TAD: AC = AC + M[addr] (two's complement)"""
        ea = self.get_effective_address(addr, indirect)
        result = self.ac + self.memory[ea]
        self.link = (result >> 18) & 1
        self.ac = result & 0o777777

    def op_isz(self, addr, indirect):
        """ISZ: M[addr]++, skip if zero"""
        ea = self.get_effective_address(addr, indirect)
        self.memory[ea] = (self.memory[ea] + 1) & 0o777777
        if self.memory[ea] == 0:
            self.pc = (self.pc + 1) & 0o7777

    def op_dca(self, addr, indirect):
        """DCA: M[addr] = AC, AC = 0"""
        ea = self.get_effective_address(addr, indirect)
        self.memory[ea] = self.ac
        self.ac = 0

    def op_jms(self, addr, indirect):
        """JMS: Jump to subroutine"""
        ea = self.get_effective_address(addr, indirect)
        self.memory[ea] = self.pc
        self.pc = (ea + 1) & 0o7777

    def op_jmp(self, addr, indirect):
        """JMP: Jump"""
        ea = self.get_effective_address(addr, indirect)
        self.pc = ea

    def op_iot(self, addr, indirect):
        """IOT: I/O transfer (simplified)"""
        device = (addr >> 6) & 0o77
        function = addr & 0o77

        if device == 0o03:  # Console I/O
            if function == 0o04:  # Output character
                char = self.ac & 0o177  # 7-bit ASCII
                self.console_output.append(chr(char))
                print(chr(char), end='')
            elif function == 0o06:  # Input character
                if self.console_input:
                    char = ord(self.console_input.pop(0))
                    self.ac = char & 0o177
                else:
                    self.ac = 0  # No input available

    def op_opr(self, addr, indirect):
        """OPR: Operate instruction (microcoded)"""
        # Simplified OPR implementation
        if addr & 0o400:  # CLA - Clear AC
            self.ac = 0
        if addr & 0o200:  # CLL - Clear Link
            self.link = 0
        if addr & 0o100:  # CMA - Complement AC
            self.ac = (~self.ac) & 0o777777
        if addr & 0o040:  # CML - Complement Link
            self.link = 1 - self.link
        if addr & 0o020:  # RAR - Rotate AC and Link right
            new_link = self.ac & 1
            self.ac = (self.ac >> 1) | (self.link << 17)
            self.link = new_link
        if addr & 0o010:  # RAL - Rotate AC and Link left
            new_link = (self.ac >> 17) & 1
            self.ac = ((self.ac << 1) & 0o777777) | self.link
            self.link = new_link
        if addr & 0o004:  # IAC - Increment AC
            self.ac = (self.ac + 1) & 0o777777
        if addr & 0o002:  # SMA - Skip on minus AC
            if self.ac & 0o400000:  # Sign bit set
                self.pc = (self.pc + 1) & 0o7777
        if addr & 0o001:  # SZA - Skip on zero AC
            if self.ac == 0:
                self.pc = (self.pc + 1) & 0o7777

    def     http://localhost:8000run(self, max_steps=None):
        """Run the emulator"""
        steps = 0
        try:
            while True:
                if max_steps and steps >= max_steps:
                    break
                self.fetch()
                self.decode_execute()
                steps += 1
        except KeyboardInterrupt:
            print("\nExecution interrupted")
        except Exception as e:
            print(f"\nExecution error: {e}")

        return steps

    def dump_registers(self):
        """Dump current register state"""
        print(f"PC: {oct(self.pc)} AC: {oct(self.ac)} MQ: {oct(self.mq)} Link: {self.link}")

    def dump_memory(self, start=0, end=16):
        """Dump memory contents"""
        for i in range(start, min(end, len(self.memory))):
            if i % 8 == 0:
                print(f"\n{oct(i):>6}: ", end='')
            print(f"{oct(self.memory[i]):>7}", end='')
        print()


def create_hello_world():
    """Create a simple Hello World program"""
    def instr(opcode, addr=0, indirect=0):
        return (opcode << 13) | (indirect << 12) | addr

    program = []
    labels = {}

    def label(name):
        labels[name] = len(program)

    def emit(opcode, addr=0, indirect=0):
        program.append(instr(opcode, addr, indirect))
        return len(program) - 1

    def word(value):
        program.append(value)

    jmp_loop = emit(5, 0)
    label('data')
    for ch in [0o110, 0o145, 0o154, 0o154, 0o157, 0o040, 0o127, 0o157, 0o162, 0o154, 0o144, 0o041, 0o000]:
        word(ch)

    label('loop')
    emit(7, 0o600)  # CLA CLL
    tad_ptr = emit(1, 0, 1)    # TAD @PTR placeholder
    emit(7, 0o1)     # OPR SZA
    jmp_out = emit(5, 0)
    emit(5, 0)       # JMP DONE placeholder

    label('out')
    emit(6, 0o304)  # IOT output
    isz_ptr = emit(2, 0, 0)
    emit(5, 0)       # JMP LOOP placeholder

    label('done')
    emit(5, 0)       # DONE self-loop placeholder

    label('ptr')
    word(0)

    program[jmp_loop] = instr(5, labels['loop'])
    program[tad_ptr] = instr(1, labels['ptr'], 1)
    program[jmp_out] = instr(5, labels['out'])
    program[isz_ptr] = instr(2, labels['ptr'])
    program[len(program) - 2] = instr(5, labels['loop'])
    program[len(program) - 1] = instr(5, labels['done'])
    program[labels['ptr']] = labels['data']

    return program


def main():
    print("PDP-7 Emulator")
    print("==============")

    pdp7 = PDP7()

    # Load Hello World program
    program = create_hello_world()
    pdp7.load_program(program, 0)

    print("Loaded Hello World program")
    print("Running...")

    # Run the program
    steps = pdp7.run(max_steps=1000)

    print(f"\nExecuted {steps} instructions")
    pdp7.dump_registers()

    print("\nConsole output:")
    print(''.join(pdp7.console_output))


if __name__ == "__main__":
    main()
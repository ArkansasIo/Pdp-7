# PDP-7 Emulator

A Python-based emulator for the DEC PDP-7 computer.

## Features

- 18-bit word architecture
- 8K words (16KB) of memory
- Basic instruction set including AND, TAD, ISZ, DCA, JMS, JMP, IOT, OPR
- Console I/O support
- Indirect addressing

## Usage

Run the emulator:

```bash
python pdp7.py
```

Run the HTTP API server:

```bash
python api.py
```

Open the browser interface at:

```text
http://localhost:8000
```

Then use one of the endpoints:

- `GET /hello` — execute the built-in Hello World program
- `POST /run` — execute a custom program

Example `curl` request:

```bash
curl -X POST http://localhost:8000/run \
  -H 'Content-Type: application/json' \
  -d '{"program": ["0o7200", "0o1220", "0o3600"], "max_steps": 100}'
```

This will execute your program on the PDP-7 emulator and return the console output and final register state.

## Architecture

The PDP-7 was a 18-bit minicomputer introduced by Digital Equipment Corporation in 1964. This emulator implements the core CPU, memory, and basic I/O operations.

### Registers
- **AC**: Accumulator (18 bits)
- **MQ**: Multiplier/Quotient (18 bits)
- **PC**: Program Counter (13 bits)
- **MB**: Memory Buffer (18 bits)
- **IR**: Instruction Register (18 bits)
- **Link**: Carry/Link bit

### Instruction Format
Instructions are 18-bit words with the format:
```
Bits 17-15: Opcode (3 bits)
Bit 14: Indirect addressing flag
Bits 13-0: Address (13 bits)
```

## Sample Program

The included Hello World program demonstrates:
- Data storage and retrieval
- Loop constructs
- Console output using IOT instructions
- Subroutine calls

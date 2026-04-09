const programInput = document.getElementById('programInput');
const runButton = document.getElementById('runButton');
const helloButton = document.getElementById('helloButton');
const clearOutput = document.getElementById('clearOutput');
const outputArea = document.getElementById('consoleOutput');
const regPc = document.getElementById('regPc');
const regAc = document.getElementById('regAc');
const regMq = document.getElementById('regMq');
const regLink = document.getElementById('regLink');
const regSteps = document.getElementById('regSteps');

const sampleProgram = [
  '0o70600',
  '0o20004',
  '0o60032',
  '0o50021',
  '0o110',
  '0o145',
  '0o154',
  '0o154',
  '0o157',
  '0o040',
  '0o127',
  '0o157',
  '0o162',
  '0o154',
  '0o144',
  '0o041',
  '0o000',
  '0o160600',
  '0o30032',
  '0o160001',
  '0o120023',
  '0o120000',
  '0o140304',
  '0o40032',
  '0o120021',
  '0o120031',
  '0o4',
];

function updateRegisters(registers, steps) {
  regPc.textContent = registers.pc;
  regAc.textContent = registers.ac;
  regMq.textContent = registers.mq;
  regLink.textContent = registers.link;
  regSteps.textContent = steps;
}

function appendOutput(text) {
  outputArea.textContent += text;
  outputArea.scrollTop = outputArea.scrollHeight;
}

function clearOutputArea() {
  outputArea.textContent = '';
}

function parseTokens(text) {
  const tokens = text
    .split(/[,\n]+/)
    .map((token) => token.trim())
    .filter(Boolean);

  return tokens.map((token) => {
    if (/^0[oO]/.test(token)) {
      return token;
    }
    if (/^0x/i.test(token)) {
      return token;
    }
    if (/^[0-7]+$/.test(token)) {
      return '0o' + token;
    }
    return token;
  });
}

async function runProgram(programTokens) {
  try {
    const response = await fetch('/run', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ program: programTokens, max_steps: 1000 }),
    });

    const data = await response.json();
    if (!response.ok) {
      appendOutput(`Error: ${data.error || response.statusText}\n`);
      return;
    }

    clearOutputArea();
    appendOutput(data.output || '');
    updateRegisters(data.registers, data.steps);
  } catch (error) {
    appendOutput(`Network error: ${error.message}\n`);
  }
}

async function runHelloWorld() {
  try {
    const response = await fetch('/hello');
    const data = await response.json();
    if (!response.ok) {
      appendOutput(`Error: ${data.error || response.statusText}\n`);
      return;
    }

    clearOutputArea();
    appendOutput(data.output || '');
    updateRegisters(data.registers, data.steps);
  } catch (error) {
    appendOutput(`Network error: ${error.message}\n`);
  }
}

runButton.addEventListener('click', () => {
  const tokens = parseTokens(programInput.value);
  if (!tokens.length) {
    appendOutput('Please enter a PDP-7 program.\n');
    return;
  }
  runProgram(tokens);
});

helloButton.addEventListener('click', () => {
  runHelloWorld();
});

clearOutput.addEventListener('click', () => {
  clearOutputArea();
});

programInput.value = sampleProgram.join('\n');

export const FIB_GATES = [
  { gate: 'F0', fib: 0, label: 'Origin' },
  { gate: 'F1', fib: 1, label: 'Spark' },
  { gate: 'F2', fib: 1, label: 'Mirror' },
  { gate: 'F3', fib: 2, label: 'Triad I' },
  { gate: 'F4', fib: 3, label: 'Tension' },
  { gate: 'F5', fib: 5, label: 'Restraint' },
  { gate: 'F6', fib: 8, label: 'Collision' },
  { gate: 'F7', fib: 13, label: 'Triad II' },
  { gate: 'F8', fib: 21, label: 'Apex' },
  { gate: 'F9', fib: 34, label: 'Horizon' },
  { gate: 'F10', fib: 55, label: 'Cascade' },
  { gate: 'F11', fib: 89, label: 'Sovereign' },
  { gate: 'F12', fib: 144, label: 'Zodiac Seal' }
];

export function rollOptionalChessDice(fibIndex = 3, enabled = false) {
  const gate = FIB_GATES[Math.max(0, Math.min(FIB_GATES.length - 1, fibIndex))];
  if (!enabled) {
    return { enabled: false, gate, dice: [], total: 0, attack3dCue: 'pure-chess' };
  }
  const dice = Array.from({ length: 6 }, () => 1 + Math.floor(Math.random() * 6));
  const total = dice.reduce((a, b) => a + b, 0);
  const attack3dCue = total >= 28 ? 'rift-nova' : total >= 18 ? 'arc-strike' : 'ember-tap';
  return { enabled: true, gate, dice, total, attack3dCue };
}

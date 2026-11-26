const readline = require('node:readline');
const {analyze} = require('../src/engine.cjs');
const rl = readline.createInterface({input: process.stdin, crlfDelay: Infinity});
rl.on('line', line => {
  try {
    const {n, patterns, budget} = JSON.parse(line);
    process.stdout.write(JSON.stringify({results: patterns.map(a => analyze(n, a, budget))}) + '\n');
  } catch (error) { process.stdout.write(JSON.stringify({error: String(error)}) + '\n'); }
});

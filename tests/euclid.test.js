const assert = require("node:assert/strict");
const test = require("node:test");
const { gcdEuclid, extendedEuclid, modularInverse } = require("../src/algorithms/euclid");

test("Euclides calcula MCD(252, 198) = 18 y registra pasos", () => {
  const result = gcdEuclid("252", "198");

  assert.equal(result.gcd, 18n);
  assert.deepEqual(
    result.steps.map((step) => step.remainder),
    [54n, 36n, 18n, 0n]
  );
});

test("Euclides acepta signos negativos y mantiene MCD positivo", () => {
  const result = gcdEuclid("-252", "198");

  assert.equal(result.gcd, 18n);
});

test("Euclides rechaza MCD(0, 0)", () => {
  assert.throws(() => gcdEuclid("0", "0"), /MCD\(0, 0\)/);
});

test("Euclides extendido calcula coeficientes de Bezout para 240 y 46", () => {
  const result = extendedEuclid("240", "46");

  assert.equal(result.gcd, 2n);
  assert.equal(result.x, -9n);
  assert.equal(result.y, 47n);
  assert.equal(result.verification, 2n);
});

test("Euclides extendido funciona con numeros negativos", () => {
  const result = extendedEuclid("-240", "46");

  assert.equal(result.gcd, 2n);
  assert.equal((-240n * result.x) + (46n * result.y), 2n);
});

test("Euclides extendido calcula inverso multiplicativo modular", () => {
  const res1 = modularInverse("3", "11");
  assert.equal(res1.exists, true);
  assert.equal(res1.inverse, 4n);

  const res2 = modularInverse("10", "17");
  assert.equal(res2.exists, true);
  assert.equal(res2.inverse, 12n);

  const res3 = modularInverse("4", "8");
  assert.equal(res3.exists, false);
});

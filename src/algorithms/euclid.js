(function attachEuclid(global, factory) {
  const api = factory();

  if (typeof module === "object" && module.exports) {
    module.exports = api;
  }

  global.CryptoEdu = global.CryptoEdu || {};
  global.CryptoEdu.euclid = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function buildEuclidApi() {
  function parseInteger(value, label) {
    const text = String(value).trim();

    if (!/^-?\d+$/.test(text)) {
      throw new Error(`${label} debe ser un numero entero.`);
    }

    return BigInt(text);
  }

  function abs(value) {
    return value < 0n ? -value : value;
  }

  function sign(value) {
    return value < 0n ? -1n : 1n;
  }

  function gcdEuclid(aInput, bInput) {
    let a = abs(parseInteger(aInput, "a"));
    let b = abs(parseInteger(bInput, "b"));
    const steps = [];

    if (a === 0n && b === 0n) {
      throw new Error("No existe MCD(0, 0).");
    }

    while (b !== 0n) {
      const quotient = a / b;
      const remainder = a % b;
      steps.push({
        dividend: a,
        divisor: b,
        quotient,
        remainder
      });
      a = b;
      b = remainder;
    }

    return {
      gcd: a,
      steps
    };
  }

  function extendedEuclid(aInput, bInput) {
    const originalA = parseInteger(aInput, "a");
    const originalB = parseInteger(bInput, "b");

    if (originalA === 0n && originalB === 0n) {
      throw new Error("No existe Euclides extendido para (0, 0).");
    }

    let oldR = abs(originalA);
    let r = abs(originalB);
    let oldS = 1n;
    let s = 0n;
    let oldT = 0n;
    let t = 1n;
    const steps = [];

    while (r !== 0n) {
      const quotient = oldR / r;
      const nextR = oldR - quotient * r;
      const nextS = oldS - quotient * s;
      const nextT = oldT - quotient * t;

      steps.push({
        quotient,
        oldR,
        r,
        nextR,
        oldS,
        s,
        nextS,
        oldT,
        t,
        nextT
      });

      oldR = r;
      r = nextR;
      oldS = s;
      s = nextS;
      oldT = t;
      t = nextT;
    }

    const x = oldS * sign(originalA);
    const y = oldT * sign(originalB);

    return {
      gcd: oldR,
      x,
      y,
      verification: originalA * x + originalB * y,
      steps
    };
  }

  function modularInverse(aInput, mInput) {
    const a = parseInteger(aInput, "a");
    const m = parseInteger(mInput, "m");
    if (m <= 0n) {
      throw new Error("El modulo m debe ser un numero entero positivo.");
    }
    const ext = extendedEuclid(a, m);
    if (ext.gcd !== 1n) {
      return {
        exists: false,
        gcd: ext.gcd,
        steps: ext.steps
      };
    }
    const inv = ((ext.x % m) + m) % m;
    return {
      exists: true,
      gcd: 1n,
      inverse: inv,
      steps: ext.steps
    };
  }

  function toDisplay(value) {
    return value.toString();
  }

  function formatLinearCombination(aInput, bInput, x, y) {
    const a = parseInteger(aInput, "a");
    const b = parseInteger(bInput, "b");
    return `${a.toString()}(${x.toString()}) + ${b.toString()}(${y.toString()}) = ${(a * x + b * y).toString()}`;
  }

  return {
    parseInteger,
    gcdEuclid,
    extendedEuclid,
    modularInverse,
    toDisplay,
    formatLinearCombination
  };
});

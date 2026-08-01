const assert = require("node:assert/strict");
const test = require("node:test");
const aesPedagogical = require("../src/algorithms/aes-pedagogical");

test("AES Pedagogico GF(2^8) multiplicacion funciona correctamente", () => {
  // Test case standard: 0x57 * 0x13 = 0xfe
  const result = aesPedagogical.mul(0x57, 0x13);
  assert.equal(result, 0xfe);

  // Identity multiplication
  assert.equal(aesPedagogical.mul(0xab, 1), 0xab);
  // Zero multiplication
  assert.equal(aesPedagogical.mul(0xab, 0), 0);
});

test("AES Pedagogico Cifra y descifra un bloque de 16 bytes", () => {
  const key = new Uint8Array(16);
  for (let i = 0; i < 16; i++) key[i] = i; // Key: 000102030405060708090a0b0c0d0e0f

  const block = new Uint8Array(16);
  for (let i = 0; i < 16; i++) block[i] = i * 16; // Block data

  const roundKeys = aesPedagogical.keyExpansion(key);
  assert.equal(roundKeys.length, 11);

  const encRes = aesPedagogical.encryptBlock(block, roundKeys);
  assert.equal(encRes.ciphertext.length, 16);
  assert.equal(encRes.history.length, 41); // 1 (Input) + 1 (Round 0 AddRoundKey) + 9 * 4 (rounds 1-9) + 3 (round 10: SubBytes, ShiftRows, AddRoundKey) = 41

  const decRes = aesPedagogical.decryptBlock(encRes.ciphertext, roundKeys);
  assert.deepEqual(decRes.plaintext, block);
});

test("AES Pedagogico Cifra y descifra texto arbitrario con padding PKCS#7", () => {
  const plainText = "Criptografia 2026 - Presentacion de AES y Euclides";
  const keyBytes = aesPedagogical.asciiToBytes("clave16byteslong"); // Exactly 16 bytes

  // Encrypt ECB
  const enc = aesPedagogical.encryptTextECB(plainText, keyBytes);
  assert.ok(enc.ciphertextHex);
  assert.ok(enc.blocks.length > 0);

  // Decrypt ECB
  const dec = aesPedagogical.decryptTextECB(enc.ciphertextHex, keyBytes);
  assert.equal(dec.plainText, plainText);
});

const assert = require("node:assert/strict");
const test = require("node:test");
const { encryptText, decryptText } = require("../src/algorithms/aes-webcrypto");

test("AES-GCM cifra y descifra conservando el texto original", async () => {
  const plainText = "Mensaje de prueba";
  const password = "clave-secreta";

  const payload = await encryptText(plainText, password, { iterations: 1000 });
  const decrypted = await decryptText(payload, password);

  assert.equal(payload.algorithm, "AES-GCM");
  assert.equal(payload.kdf, "PBKDF2-SHA256");
  assert.equal(decrypted, plainText);
});

test("AES-GCM produce paquetes distintos por salt e IV aleatorios", async () => {
  const first = await encryptText("mismo texto", "clave", { iterations: 1000 });
  const second = await encryptText("mismo texto", "clave", { iterations: 1000 });

  assert.notEqual(first.salt, second.salt);
  assert.notEqual(first.iv, second.iv);
  assert.notEqual(first.ciphertext, second.ciphertext);
});

test("AES-GCM falla con contrasena incorrecta", async () => {
  const payload = await encryptText("secreto", "clave-correcta", { iterations: 1000 });

  await assert.rejects(() => decryptText(payload, "clave-incorrecta"));
});

(function attachAes(global, factory) {
  const api = factory(global);

  if (typeof module === "object" && module.exports) {
    module.exports = api;
  }

  global.CryptoEdu = global.CryptoEdu || {};
  global.CryptoEdu.aes = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function buildAesApi(global) {
  const encoder = new TextEncoder();
  const decoder = new TextDecoder();
  const DEFAULT_ITERATIONS = 210000;

  function getCrypto() {
    if (global.crypto && global.crypto.subtle && global.crypto.getRandomValues) {
      return global.crypto;
    }

    if (typeof require === "function") {
      return require("node:crypto").webcrypto;
    }

    throw new Error("Web Crypto no esta disponible en este entorno.");
  }

  function bytesToBase64(bytes) {
    if (typeof Buffer !== "undefined") {
      return Buffer.from(bytes).toString("base64");
    }

    let binary = "";
    bytes.forEach((byte) => {
      binary += String.fromCharCode(byte);
    });
    return btoa(binary);
  }

  function base64ToBytes(base64) {
    if (typeof Buffer !== "undefined") {
      return new Uint8Array(Buffer.from(base64, "base64"));
    }

    const binary = atob(base64);
    return Uint8Array.from(binary, (char) => char.charCodeAt(0));
  }

  async function deriveAesKey(password, salt, iterations) {
    if (!password) {
      throw new Error("La contrasena no puede estar vacia.");
    }

    const crypto = getCrypto();
    const keyMaterial = await crypto.subtle.importKey(
      "raw",
      encoder.encode(password),
      { name: "PBKDF2" },
      false,
      ["deriveKey"]
    );

    return crypto.subtle.deriveKey(
      {
        name: "PBKDF2",
        salt,
        iterations,
        hash: "SHA-256"
      },
      keyMaterial,
      { name: "AES-GCM", length: 256 },
      false,
      ["encrypt", "decrypt"]
    );
  }

  async function encryptText(plainText, password, options) {
    const config = options || {};
    const crypto = getCrypto();
    const iterations = config.iterations || DEFAULT_ITERATIONS;
    const salt = config.salt || crypto.getRandomValues(new Uint8Array(16));
    const iv = config.iv || crypto.getRandomValues(new Uint8Array(12));
    const key = await deriveAesKey(password, salt, iterations);
    const cipherBuffer = await crypto.subtle.encrypt(
      { name: "AES-GCM", iv },
      key,
      encoder.encode(String(plainText))
    );

    return {
      version: 1,
      algorithm: "AES-GCM",
      keyLength: 256,
      kdf: "PBKDF2-SHA256",
      iterations,
      salt: bytesToBase64(salt),
      iv: bytesToBase64(iv),
      ciphertext: bytesToBase64(new Uint8Array(cipherBuffer))
    };
  }

  async function decryptText(payload, password) {
    const parsed = typeof payload === "string" ? JSON.parse(payload) : payload;

    if (parsed.algorithm !== "AES-GCM" || parsed.kdf !== "PBKDF2-SHA256") {
      throw new Error("El paquete cifrado no tiene el formato esperado.");
    }

    const crypto = getCrypto();
    const salt = base64ToBytes(parsed.salt);
    const iv = base64ToBytes(parsed.iv);
    const ciphertext = base64ToBytes(parsed.ciphertext);
    const key = await deriveAesKey(password, salt, parsed.iterations || DEFAULT_ITERATIONS);
    const plainBuffer = await crypto.subtle.decrypt(
      { name: "AES-GCM", iv },
      key,
      ciphertext
    );

    return decoder.decode(plainBuffer);
  }

  return {
    DEFAULT_ITERATIONS,
    bytesToBase64,
    base64ToBytes,
    encryptText,
    decryptText
  };
});

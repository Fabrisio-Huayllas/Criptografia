"""
aes_core.py — Núcleo didáctico del algoritmo AES-128.

Implementa el cifrado AES sobre bloques de 16 bytes en modo ECB con
relleno PKCS#7. Igual que en ``eea_core.py``, el objetivo no es solo
cifrar, sino también devolver una traza narrada de cada paso para que
cualquier interfaz pueda mostrar el procedimiento completo.

Esta versión está escrita en Python puro, sin dependencias externas.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

AESStage = Literal[
	"key_schedule",
	"input",
	"add_round_key",
	"sub_bytes",
	"shift_rows",
	"mix_columns",
	"final_add_round_key",
	"ciphertext",
]

_BLOCK_SIZE = 16
_NB = 4
_NK = 4
_NR = 10


def _xtime(byte: int) -> int:
	"""Multiplicación por 2 en GF(2^8)."""
	shifted = (byte << 1) & 0xFF
	return shifted ^ 0x1B if byte & 0x80 else shifted


def _gf_mul(a: int, b: int) -> int:
	"""Multiplicación genérica en el campo de Rijndael."""
	result = 0
	left = a
	right = b
	while right:
		if right & 1:
			result ^= left
		left = _xtime(left)
		right >>= 1
	return result


def _gf_pow(base: int, exponent: int) -> int:
	"""Potencia en GF(2^8) por exponenciación binaria."""
	result = 1
	factor = base
	power = exponent
	while power:
		if power & 1:
			result = _gf_mul(result, factor)
		factor = _gf_mul(factor, factor)
		power >>= 1
	return result


def _rotl8(value: int, shift: int) -> int:
	"""Rota un byte a la izquierda."""
	shift %= 8
	return ((value << shift) | (value >> (8 - shift))) & 0xFF


def _aes_sbox(byte: int) -> int:
	"""Calcula el byte de la S-Box de AES sin usar tablas externas."""
	inverse = 0 if byte == 0 else _gf_pow(byte, 254)
	value = inverse
	return (
		value
		^ _rotl8(value, 1)
		^ _rotl8(value, 2)
		^ _rotl8(value, 3)
		^ _rotl8(value, 4)
		^ 0x63
	) & 0xFF


S_BOX = tuple(_aes_sbox(index) for index in range(256))
INV_S_BOX_LIST = [0] * 256
for index, value in enumerate(S_BOX):
	INV_S_BOX_LIST[value] = index
INV_S_BOX = tuple(INV_S_BOX_LIST)

RCON_VALUES: list[int] = []
current_rcon = 0x01
for _ in range(_NR):
	RCON_VALUES.append(current_rcon)
	current_rcon = _xtime(current_rcon)
RCON = tuple(RCON_VALUES)


@dataclass(frozen=True)
class AESStep:
	"""Una fila completa de la traza del AES, con su explicación."""

	i: int
	block: int | None
	round_index: int | None
	stage: AESStage
	state: str
	explanation: str


@dataclass(frozen=True)
class AESResult:
	"""Encapsula el resultado completo de una ejecución de AES-128."""

	steps: list[AESStep]
	plaintext: str
	key: str
	ciphertext: bytes
	block_count: int
	padding_bytes: int
	mode: str
	round_keys: list[str] = field(default_factory=list)
	conclusion: list[str] = field(default_factory=list)

	@property
	def ciphertext_hex(self) -> str:
		"""Devuelve el ciphertext en hexadecimal mayúsculo."""
		return self.ciphertext.hex().upper()


def _coerce_bytes(value: str | bytes, label: str) -> bytes:
	"""Acepta texto o bytes y devuelve una secuencia de bytes."""
	if isinstance(value, bytes):
		return value
	if isinstance(value, str):
		return value.encode("utf-8")
	raise TypeError(f"{label} debe ser str o bytes.")


def _bytes_to_state(block: bytes) -> list[list[int]]:
	"""Convierte 16 bytes en una matriz AES de 4 columnas por 4 filas."""
	return [[block[column * 4 + row] for row in range(4)] for column in range(_NB)]


def _state_to_bytes(state: list[list[int]]) -> bytes:
	"""Convierte la matriz AES de nuevo a bytes planos."""
	return bytes(state[column][row] for column in range(_NB) for row in range(4))


def _format_state(state: list[list[int]]) -> str:
	"""Representa el estado como una matriz hexadecimal legible."""
	rows = []
	for row in range(4):
		rows.append(" ".join(f"{state[column][row]:02X}" for column in range(_NB)))
	return " | ".join(rows)


def _rot_word(word: bytes) -> bytes:
	"""Rota una palabra de 4 bytes una posición a la izquierda."""
	return word[1:] + word[:1]


def _sub_word(word: bytes) -> bytes:
	"""Aplica la S-Box a cada byte de una palabra."""
	return bytes(S_BOX[byte] for byte in word)


def _xor_words(left: bytes, right: bytes) -> bytes:
	"""XOR byte a byte entre dos palabras de 4 bytes."""
	return bytes(a ^ b for a, b in zip(left, right))


def _expand_key_128(key: bytes) -> list[bytes]:
	"""Expansión de clave AES-128: 11 round keys de 16 bytes."""
	if len(key) != _BLOCK_SIZE:
		raise ValueError("AES-128 requiere una clave de exactamente 16 bytes.")

	words = [key[index : index + 4] for index in range(0, _BLOCK_SIZE, 4)]
	for word_index in range(_NK, _NB * (_NR + 1)):
		temp = words[word_index - 1]
		if word_index % _NK == 0:
			temp = _sub_word(_rot_word(temp))
			temp = bytes([temp[0] ^ RCON[(word_index // _NK) - 1], *temp[1:]])
		words.append(_xor_words(words[word_index - _NK], temp))

	return [b"".join(words[index : index + _NB]) for index in range(0, len(words), _NB)]


def _add_round_key(state: list[list[int]], round_key: bytes) -> list[list[int]]:
	"""Aplica XOR entre el estado y una round key."""
	key_state = _bytes_to_state(round_key)
	return [
		[state[column][row] ^ key_state[column][row] for row in range(4)]
		for column in range(_NB)
	]


def _sub_bytes(state: list[list[int]]) -> list[list[int]]:
	"""Sustituye cada byte del estado usando la S-Box."""
	return [[S_BOX[byte] for byte in column] for column in state]


def _shift_rows(state: list[list[int]]) -> list[list[int]]:
	"""Desplaza las filas del estado según el estándar AES."""
	rows = [[state[column][row] for column in range(_NB)] for row in range(4)]
	shifted_rows = [row[index:] + row[:index] for index, row in enumerate(rows)]
	return [[shifted_rows[row][column] for row in range(4)] for column in range(_NB)]


def _mix_columns(state: list[list[int]]) -> list[list[int]]:
	"""Mezcla cada columna con la matriz fija de AES."""
	mixed: list[list[int]] = []
	for column in state:
		a0, a1, a2, a3 = column
		mixed.append(
			[
				_gf_mul(a0, 2) ^ _gf_mul(a1, 3) ^ a2 ^ a3,
				a0 ^ _gf_mul(a1, 2) ^ _gf_mul(a2, 3) ^ a3,
				a0 ^ a1 ^ _gf_mul(a2, 2) ^ _gf_mul(a3, 3),
				_gf_mul(a0, 3) ^ a1 ^ a2 ^ _gf_mul(a3, 2),
			]
		)
	return mixed


def _pad_pkcs7(data: bytes) -> tuple[bytes, int]:
	"""Añade relleno PKCS#7 para completar el último bloque."""
	padding_bytes = _BLOCK_SIZE - (len(data) % _BLOCK_SIZE)
	if padding_bytes == 0:
		padding_bytes = _BLOCK_SIZE
	return data + bytes([padding_bytes] * padding_bytes), padding_bytes


def _explain_key_schedule(round_index: int, round_key: bytes) -> str:
	"""Narración de la expansión de clave."""
	if round_index == 0:
		return (
			"Clave maestra: los 16 bytes iniciales se copian como round key 0, "
			"que será el punto de partida de todo el cifrado."
		)
	return (
		f"Expansión de clave para la ronda {round_index}: rotamos la última "
		f"palabra, la pasamos por la S-Box y la combinamos con Rcon para "
		f"generar la nueva semilla. Luego, con XOR sucesivos, obtenemos la "
		f"round key completa de 16 bytes: {_format_state(_bytes_to_state(round_key))}."
	)


def _explain_input_block(block_index: int, block: bytes) -> str:
	"""Narración de la carga del bloque en el estado AES."""
	return (
		f"Bloque {block_index}: convertimos los 16 bytes de entrada al estado "
		f"4x4 de AES. Estado inicial: {_format_state(_bytes_to_state(block))}."
	)


def _explain_stage(block_index: int, round_index: int, stage: str) -> str:
	"""Narración breve para cada transformación principal."""
	if stage == "add_round_key" and round_index == 0:
		return (
			f"Bloque {block_index}, ronda 0: aplicamos AddRoundKey para mezclar "
			f"el bloque con la clave maestra."
		)
	if stage == "sub_bytes":
		return (
			f"Bloque {block_index}, ronda {round_index}: aplicamos SubBytes y "
			f"reemplazamos cada byte por su valor en la S-Box."
		)
	if stage == "shift_rows":
		return (
			f"Bloque {block_index}, ronda {round_index}: desplazamos las filas "
			f"del estado para difundir los bytes entre columnas."
		)
	if stage == "mix_columns":
		return (
			f"Bloque {block_index}, ronda {round_index}: aplicamos MixColumns "
			f"para combinar algebraicamente cada columna en GF(2^8)."
		)
	if stage == "final_add_round_key":
		return (
			f"Bloque {block_index}, ronda final {round_index}: cerramos el "
			f"cifrado con AddRoundKey. En la última ronda AES no se aplica "
			f"MixColumns."
		)
	return (
		f"Bloque {block_index}, ronda {round_index}: aplicamos AddRoundKey "
		f"con la round key correspondiente."
	)


def _append_step(
	steps: list[AESStep],
	block: int | None,
	round_index: int | None,
	stage: AESStage,
	state: list[list[int]],
	explanation: str,
) -> None:
	steps.append(
		AESStep(
			i=len(steps),
			block=block,
			round_index=round_index,
			stage=stage,
			state=_format_state(state),
			explanation=explanation,
		)
	)


def _build_conclusion(
	plaintext_length: int,
	block_count: int,
	padding_bytes: int,
	ciphertext_hex: str,
) -> list[str]:
	"""Construye la narración final del cifrado."""
	return [
		f"Entrada: se cifraron {plaintext_length} bytes de texto plano en {block_count} bloque(s) de AES-128.",
		f"Relleno: se añadieron {padding_bytes} byte(s) PKCS#7 para completar el último bloque de 16 bytes.",
		f"Salida: el ciphertext final en hexadecimal es {ciphertext_hex}.",
		"Este núcleo usa AES-128 en modo ECB para mantener visible la secuencia algebraica del algoritmo.",
	]


def run_aes(plaintext: str | bytes, key: str | bytes) -> AESResult:
	"""
	Ejecuta AES-128 sobre una entrada arbitraria.

	El texto plano se cifra en modo ECB con relleno PKCS#7. La clave debe
	contener exactamente 16 bytes una vez codificada en UTF-8.

	Args:
		plaintext: texto o bytes a cifrar.
		key: clave maestra del AES-128.

	Returns:
		AESResult con la traza completa, las round keys y el ciphertext.

	Raises:
		TypeError: si alguno de los argumentos no es texto ni bytes.
		ValueError: si la clave no tiene exactamente 16 bytes.
	"""
	plaintext_bytes = _coerce_bytes(plaintext, "plaintext")
	key_bytes = _coerce_bytes(key, "key")

	if len(key_bytes) != _BLOCK_SIZE:
		raise ValueError("AES-128 requiere una clave de exactamente 16 bytes.")

	round_keys = _expand_key_128(key_bytes)
	steps: list[AESStep] = []
	round_keys_hex = [round_key.hex().upper() for round_key in round_keys]

	for round_index, round_key in enumerate(round_keys):
		state = _bytes_to_state(round_key)
		_append_step(
			steps,
			block=None,
			round_index=round_index,
			stage="key_schedule",
			state=state,
			explanation=_explain_key_schedule(round_index, round_key),
		)

	padded_plaintext, padding_bytes = _pad_pkcs7(plaintext_bytes)
	ciphertext_blocks: list[bytes] = []
	block_count = len(padded_plaintext) // _BLOCK_SIZE

	for block_number in range(block_count):
		block_index = block_number + 1
		block = padded_plaintext[block_number * _BLOCK_SIZE : (block_number + 1) * _BLOCK_SIZE]
		state = _bytes_to_state(block)
		_append_step(
			steps,
			block=block_index,
			round_index=None,
			stage="input",
			state=state,
			explanation=_explain_input_block(block_index, block),
		)

		state = _add_round_key(state, round_keys[0])
		_append_step(
			steps,
			block=block_index,
			round_index=0,
			stage="add_round_key",
			state=state,
			explanation=_explain_stage(block_index, 0, "add_round_key"),
		)

		for round_index in range(1, _NR):
			state = _sub_bytes(state)
			_append_step(
				steps,
				block=block_index,
				round_index=round_index,
				stage="sub_bytes",
				state=state,
				explanation=_explain_stage(block_index, round_index, "sub_bytes"),
			)

			state = _shift_rows(state)
			_append_step(
				steps,
				block=block_index,
				round_index=round_index,
				stage="shift_rows",
				state=state,
				explanation=_explain_stage(block_index, round_index, "shift_rows"),
			)

			state = _mix_columns(state)
			_append_step(
				steps,
				block=block_index,
				round_index=round_index,
				stage="mix_columns",
				state=state,
				explanation=_explain_stage(block_index, round_index, "mix_columns"),
			)

			state = _add_round_key(state, round_keys[round_index])
			_append_step(
				steps,
				block=block_index,
				round_index=round_index,
				stage="add_round_key",
				state=state,
				explanation=_explain_stage(block_index, round_index, "add_round_key"),
			)

		state = _sub_bytes(state)
		_append_step(
			steps,
			block=block_index,
			round_index=_NR,
			stage="sub_bytes",
			state=state,
			explanation=_explain_stage(block_index, _NR, "sub_bytes"),
		)

		state = _shift_rows(state)
		_append_step(
			steps,
			block=block_index,
			round_index=_NR,
			stage="shift_rows",
			state=state,
			explanation=_explain_stage(block_index, _NR, "shift_rows"),
		)

		state = _add_round_key(state, round_keys[_NR])
		_append_step(
			steps,
			block=block_index,
			round_index=_NR,
			stage="final_add_round_key",
			state=state,
			explanation=_explain_stage(block_index, _NR, "final_add_round_key"),
		)

		ciphertext_block = _state_to_bytes(state)
		ciphertext_blocks.append(ciphertext_block)
		_append_step(
			steps,
			block=block_index,
			round_index=_NR,
			stage="ciphertext",
			state=state,
			explanation=(
				f"Bloque {block_index}: el estado final ya es el bloque cifrado. "
				f"Bytes producidos: {ciphertext_block.hex().upper()}."
			),
		)

	ciphertext = b"".join(ciphertext_blocks)
	ciphertext_hex = ciphertext.hex().upper()

	return AESResult(
		steps=steps,
		plaintext=plaintext_bytes.decode("utf-8", errors="replace"),
		key=key_bytes.decode("utf-8", errors="replace"),
		ciphertext=ciphertext,
		block_count=block_count,
		padding_bytes=padding_bytes,
		mode="AES-128 / ECB / PKCS#7",
		round_keys=round_keys_hex,
		conclusion=_build_conclusion(
			plaintext_length=len(plaintext_bytes),
			block_count=block_count,
			padding_bytes=padding_bytes,
			ciphertext_hex=ciphertext_hex,
		),
	)


encrypt_aes_128 = run_aes


__all__ = [
	"AESResult",
	"AESStep",
	"encrypt_aes_128",
	"run_aes",
]

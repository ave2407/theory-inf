def xor_bits(left: str, right: str) -> str:
    return "".join(str(int(a) ^ int(b)) for a, b in zip(left, right, strict=True))


def encode(message: str, generator: list[str]) -> str:
    codeword = "0" * len(generator[0])
    for bit, row in zip(message, generator, strict=True):
        if bit == "1":
            codeword = xor_bits(codeword, row)
    return codeword

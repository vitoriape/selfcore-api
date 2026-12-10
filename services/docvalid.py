import re


def validate_cpf(value: str):
    cpf = str(value or "").strip()

    if not cpf:
        return (
            False,
            "CPF_INVALID_EMPTY",
            "Invalid document."
        )

    if not re.fullmatch(r"[0-9]+", cpf):
        return (
            False,
            "CPF_INVALID_FORMAT",
            "Invalid document."
        )

    if len(cpf) != 11:
        return (
            False,
            "CPF_INVALID_LENGTH",
            "Invalid document."
        )

    if cpf == cpf[0] * 11:
        return (
            False,
            "CPF_INVALID_DIGITS",
            "Invalid document."
        )

    def calc_digit(base, factor):
        total = sum(
            int(digit) * weight
            for digit, weight in zip(base, range(factor, 1, -1))
        )

        remainder = (total * 10) % 11

        return 0 if remainder == 10 else remainder

    first_digit = calc_digit(cpf[:9], 10)
    second_digit = calc_digit(cpf[:10], 11)

    if first_digit != int(cpf[9]) or second_digit != int(cpf[10]):
        return (
            False,
            "CPF_INVALID_DIGITS",
            "Invalid document."
        )

    return True, "CPF_VALID", None


def validate_cnpj(value: str):
    cnpj = str(value or "").strip()

    if not cnpj:
        return (
            False,
            "CNPJ_INVALID_EMPTY",
            "Invalid document."
        )

    if not re.fullmatch(r"[A-Za-z0-9]+", cnpj):
        return (
            False,
            "CNPJ_INVALID_FORMAT",
            "Invalid document."
        )

    if len(cnpj) != 14:
        return (
            False,
            "CNPJ_INVALID_LENGTH",
            "Invalid document."
        )

    if not re.fullmatch(r"[0-9]{2}", cnpj[-2:]):
        return (
            False,
            "CNPJ_INVALID_FORMAT",
            "Invalid document."
        )

    cnpj_calc = cnpj.upper()

    if cnpj_calc == cnpj_calc[0] * 14:
        return (
            False,
            "CNPJ_INVALID_DIGITS",
            "Invalid document."
        )

    def char_value(char):
        return ord(char) - 48

    def calc_digit(base, weights):
        total = sum(
            char_value(char) * weight
            for char, weight in zip(base, weights)
        )

        remainder = total % 11

        return 0 if remainder < 2 else 11 - remainder

    first_weights = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    second_weights = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]

    first_digit = calc_digit(cnpj_calc[:12], first_weights)
    second_digit = calc_digit(cnpj_calc[:12] + str(first_digit), second_weights)

    if first_digit != int(cnpj_calc[12]) or second_digit != int(cnpj_calc[13]):
        return (
            False,
            "CNPJ_INVALID_DIGITS",
            "Invalid document."
        )

    return True, "CNPJ_VALID", None
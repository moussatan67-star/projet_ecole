import re

from django.core.exceptions import ValidationError


def validate_phone_number(value):
    normalized_phone = re.sub(r"[\s().-]", "", value)
    senegalese_format = r"(?:\+221)?(?:77|78|76|70|75)\d{7}"
    international_format = r"\+[1-9]\d{7,14}"
    national_format = r"\d{8,15}"
    if not any(
        re.fullmatch(phone_format, normalized_phone)
        for phone_format in (
            senegalese_format,
            international_format,
            national_format,
        )
    ):
        raise ValidationError(
            "Saisissez un numéro valide de 8 à 15 chiffres, avec un indicatif "
            "international facultatif (ex. +33 6 12 34 56 78)."
        )

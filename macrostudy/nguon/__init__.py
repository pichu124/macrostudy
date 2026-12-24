"""Các nguồn công khai. Mỗi tệp có `URL`, `phan_tich` và `lay_diem`."""

from types import ModuleType

from macrostudy.nguon import bls, fed, nso, treasury, worldbank

NGUON: dict[str, ModuleType] = {
    "treasury": treasury,
    "fed": fed,
    "nso": nso,
    "bls": bls,
    "worldbank": worldbank,
}

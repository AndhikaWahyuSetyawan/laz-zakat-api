from datetime import datetime
import secrets
from app.config import settings
from app.models import JenisDana


KODE_DANA = {
    JenisDana.ZAKAT_FITRAH: "ZF",
    JenisDana.ZAKAT_MAAL: "ZM",
    JenisDana.INFAK_TERIKAT: "IT",
    JenisDana.INFAK_TIDAK_TERIKAT: "IU",
}


def generate_ref_number(jenis_dana: JenisDana) -> str:
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    suffix = secrets.token_hex(2).upper()
    return f"{settings.ref_prefix}-{KODE_DANA[jenis_dana]}-{timestamp}-{suffix}"

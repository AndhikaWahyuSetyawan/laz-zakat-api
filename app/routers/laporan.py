from decimal import Decimal
from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import JenisDana, Penerimaan, StatusTransaksi
from app.schemas import LaporanRingkasanResponse, RingkasanPerJenis

router = APIRouter(prefix="/api/laporan", tags=["Laporan & Ringkasan"])


@router.get("/ringkasan", response_model=LaporanRingkasanResponse)
def ringkasan_penerimaan(db: Session = Depends(get_db)):
    rows = (
        db.query(
            Penerimaan.jenis_dana,
            func.count(Penerimaan.id).label("jumlah_transaksi"),
            func.coalesce(func.sum(Penerimaan.nominal), 0).label("total_nominal"),
        )
        .filter(
            Penerimaan.is_deleted.is_(False),
            Penerimaan.status != StatusTransaksi.DIBATALKAN,
        )
        .group_by(Penerimaan.jenis_dana)
        .all()
    )

    map_rows = {row.jenis_dana: row for row in rows}
    rincian: list[RingkasanPerJenis] = []
    total_keseluruhan = Decimal("0.00")
    total_transaksi = 0

    for jenis in JenisDana:
        row = map_rows.get(jenis)
        jumlah = int(row.jumlah_transaksi) if row else 0
        nominal = Decimal(str(row.total_nominal)) if row else Decimal("0.00")
        rincian.append(
            RingkasanPerJenis(
                jenis_dana=jenis,
                jumlah_transaksi=jumlah,
                total_nominal=nominal,
            )
        )
        total_keseluruhan += nominal
        total_transaksi += jumlah

    return LaporanRingkasanResponse(
        total_keseluruhan=total_keseluruhan,
        total_transaksi_aktif=total_transaksi,
        rincian_per_jenis=rincian,
    )

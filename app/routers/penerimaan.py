from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Donatur, JenisDana, MetodePembayaran, Penerimaan, StatusTransaksi
from app.schemas import PenerimaanCreate, PenerimaanResponse, PenerimaanUpdate
from app.services.reference_generator import generate_ref_number

router = APIRouter(prefix="/api/penerimaan", tags=["Penerimaan Zakat & Infak"])


@router.post("", response_model=PenerimaanResponse, status_code=status.HTTP_201_CREATED)
def create_penerimaan(payload: PenerimaanCreate, db: Session = Depends(get_db)):
    donatur = db.query(Donatur).filter(Donatur.id == payload.id_donatur).first()
    if not donatur:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Donatur dengan ID {payload.id_donatur} tidak ditemukan",
        )

    for _ in range(5):
        ref_number = generate_ref_number(payload.jenis_dana)
        trx = Penerimaan(
            ref_number=ref_number,
            id_donatur=payload.id_donatur,
            jenis_dana=payload.jenis_dana,
            metode_pembayaran=payload.metode_pembayaran,
            no_rekening=payload.no_rekening,
            nama_bank=payload.nama_bank,
            nominal=payload.nominal,
            tgl_transaksi=payload.tgl_transaksi,
            keterangan=payload.keterangan,
            status=StatusTransaksi.DRAFT,
            is_deleted=False,
        )
        db.add(trx)
        try:
            db.commit()
            db.refresh(trx)
            return trx
        except IntegrityError:
            db.rollback()

    raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="Gagal menghasilkan nomor referensi unik setelah beberapa percobaan",
    )


@router.get("", response_model=list[PenerimaanResponse])
def list_penerimaan(
    jenis_dana: JenisDana | None = Query(default=None),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    include_cancelled: bool = Query(default=False),
    db: Session = Depends(get_db),
):
    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="start_date tidak boleh lebih besar dari end_date",
        )

    query = db.query(Penerimaan).filter(Penerimaan.is_deleted.is_(False))
    if not include_cancelled:
        query = query.filter(Penerimaan.status != StatusTransaksi.DIBATALKAN)
    if jenis_dana:
        query = query.filter(Penerimaan.jenis_dana == jenis_dana)
    if start_date:
        query = query.filter(Penerimaan.tgl_transaksi >= start_date)
    if end_date:
        query = query.filter(Penerimaan.tgl_transaksi <= end_date)

    return query.order_by(Penerimaan.tgl_transaksi.desc(), Penerimaan.id.desc()).all()


@router.get("/{identifier}", response_model=PenerimaanResponse)
def get_penerimaan(identifier: str, db: Session = Depends(get_db)):
    if identifier.isdigit():
        trx = (
            db.query(Penerimaan)
            .filter(Penerimaan.id == int(identifier), Penerimaan.is_deleted.is_(False))
            .first()
        )
    else:
        trx = (
            db.query(Penerimaan)
            .filter(Penerimaan.ref_number == identifier, Penerimaan.is_deleted.is_(False))
            .first()
        )

    if not trx:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Transaksi '{identifier}' tidak ditemukan",
        )
    return trx


@router.put("/{penerimaan_id}", response_model=PenerimaanResponse)
def update_penerimaan(penerimaan_id: int, payload: PenerimaanUpdate, db: Session = Depends(get_db)):
    trx = (
        db.query(Penerimaan)
        .filter(Penerimaan.id == penerimaan_id, Penerimaan.is_deleted.is_(False))
        .first()
    )
    if not trx:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Transaksi dengan ID {penerimaan_id} tidak ditemukan",
        )

    if trx.status == StatusTransaksi.TERVERIFIKASI:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Transaksi yang sudah TERVERIFIKASI tidak dapat diubah",
        )

    updates = payload.model_dump(exclude_unset=True)
    metode_final = updates.get("metode_pembayaran", trx.metode_pembayaran)
    rekening_final = updates.get("no_rekening", trx.no_rekening)
    bank_final = updates.get("nama_bank", trx.nama_bank)

    if metode_final == MetodePembayaran.TRANSFER_BANK and (not rekening_final or not bank_final):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="no_rekening dan nama_bank wajib diisi untuk TRANSFER_BANK",
        )

    for key, value in updates.items():
        setattr(trx, key, value)

    db.commit()
    db.refresh(trx)
    return trx


@router.delete("/{penerimaan_id}", response_model=PenerimaanResponse)
def cancel_penerimaan(penerimaan_id: int, db: Session = Depends(get_db)):
    trx = (
        db.query(Penerimaan)
        .filter(Penerimaan.id == penerimaan_id, Penerimaan.is_deleted.is_(False))
        .first()
    )
    if not trx:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Transaksi dengan ID {penerimaan_id} tidak ditemukan",
        )

    trx.status = StatusTransaksi.DIBATALKAN
    trx.is_deleted = True
    db.commit()
    db.refresh(trx)
    return trx

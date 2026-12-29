from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Donatur
from app.schemas import DonaturCreate, DonaturDetailResponse, DonaturResponse

router = APIRouter(prefix="/api/donatur", tags=["Donatur / Muzakki"])


@router.post("", response_model=DonaturResponse, status_code=status.HTTP_201_CREATED)
def create_donatur(payload: DonaturCreate, db: Session = Depends(get_db)):
    donatur = Donatur(**payload.model_dump())
    db.add(donatur)
    db.commit()
    db.refresh(donatur)
    return donatur


@router.get("", response_model=list[DonaturResponse])
def list_donatur(db: Session = Depends(get_db)):
    return db.query(Donatur).order_by(Donatur.id.desc()).all()


@router.get("/{donatur_id}", response_model=DonaturDetailResponse)
def get_donatur_detail(donatur_id: int, db: Session = Depends(get_db)):
    donatur = db.query(Donatur).filter(Donatur.id == donatur_id).first()
    if not donatur:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Donatur dengan ID {donatur_id} tidak ditemukan",
        )

    aktif_transaksi = [t for t in donatur.penerimaan if not t.is_deleted]
    return DonaturDetailResponse(
        id=donatur.id,
        nama=donatur.nama,
        nomor_hp=donatur.nomor_hp,
        email=donatur.email,
        alamat=donatur.alamat,
        created_at=donatur.created_at,
        riwayat_transaksi=aktif_transaksi,
    )

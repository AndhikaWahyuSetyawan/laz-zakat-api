from datetime import date, datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator
from app.models import JenisDana, MetodePembayaran, StatusTransaksi


class DonaturCreate(BaseModel):
    nama: str = Field(..., min_length=2, max_length=120)
    nomor_hp: str = Field(..., min_length=8, max_length=25)
    email: EmailStr
    alamat: str = Field(..., min_length=5)


class DonaturResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nama: str
    nomor_hp: str
    email: str
    alamat: str
    created_at: datetime


class PenerimaanCreate(BaseModel):
    id_donatur: int = Field(..., gt=0)
    jenis_dana: JenisDana
    metode_pembayaran: MetodePembayaran
    no_rekening: str | None = Field(default=None, max_length=50)
    nama_bank: str | None = Field(default=None, max_length=60)
    nominal: Decimal = Field(..., gt=0, max_digits=15, decimal_places=2)
    tgl_transaksi: date
    keterangan: str | None = None

    @model_validator(mode="after")
    def validate_transfer_bank(self):
        if self.metode_pembayaran == MetodePembayaran.TRANSFER_BANK:
            no_rek = (self.no_rekening or "").strip()
            bank = (self.nama_bank or "").strip()
            if not no_rek:
                raise ValueError("no_rekening wajib diisi untuk metode TRANSFER_BANK")
            if not bank:
                raise ValueError("nama_bank wajib diisi untuk metode TRANSFER_BANK")
        return self



class PenerimaanUpdate(BaseModel):
    jenis_dana: JenisDana | None = None
    metode_pembayaran: MetodePembayaran | None = None
    no_rekening: str | None = Field(default=None, max_length=50)
    nama_bank: str | None = Field(default=None, max_length=60)
    nominal: Decimal | None = Field(default=None, gt=0, max_digits=15, decimal_places=2)
    tgl_transaksi: date | None = None
    keterangan: str | None = None
    status: StatusTransaksi | None = None


class PenerimaanResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ref_number: str
    id_donatur: int
    jenis_dana: JenisDana
    metode_pembayaran: MetodePembayaran
    no_rekening: str | None
    nama_bank: str | None
    nominal: Decimal
    tgl_transaksi: date
    keterangan: str | None
    status: StatusTransaksi
    is_deleted: bool
    created_at: datetime
    updated_at: datetime


class DonaturDetailResponse(DonaturResponse):
    riwayat_transaksi: list[PenerimaanResponse] = []


class RingkasanPerJenis(BaseModel):
    jenis_dana: JenisDana
    jumlah_transaksi: int
    total_nominal: Decimal


class LaporanRingkasanResponse(BaseModel):
    total_keseluruhan: Decimal
    total_transaksi_aktif: int
    rincian_per_jenis: list[RingkasanPerJenis]

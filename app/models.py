import enum
from datetime import date, datetime
from decimal import Decimal
from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class JenisDana(str, enum.Enum):
    ZAKAT_FITRAH = "ZAKAT_FITRAH"
    ZAKAT_MAAL = "ZAKAT_MAAL"
    INFAK_TERIKAT = "INFAK_TERIKAT"
    INFAK_TIDAK_TERIKAT = "INFAK_TIDAK_TERIKAT"


class MetodePembayaran(str, enum.Enum):
    TUNAI = "TUNAI"
    TRANSFER_BANK = "TRANSFER_BANK"
    QRIS = "QRIS"


class StatusTransaksi(str, enum.Enum):
    DRAFT = "DRAFT"
    TERVERIFIKASI = "TERVERIFIKASI"
    DIBATALKAN = "DIBATALKAN"


class Donatur(Base):
    __tablename__ = "donatur"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    nama: Mapped[str] = mapped_column(String(120), nullable=False)
    nomor_hp: Mapped[str] = mapped_column(String(25), nullable=False, index=True)
    email: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    alamat: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    penerimaan: Mapped[list["Penerimaan"]] = relationship(
        back_populates="donatur",
        cascade="all, delete-orphan",
    )


class Penerimaan(Base):
    __tablename__ = "penerimaan"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    ref_number: Mapped[str] = mapped_column(String(40), unique=True, index=True, nullable=False)
    id_donatur: Mapped[int] = mapped_column(ForeignKey("donatur.id"), nullable=False, index=True)
    jenis_dana: Mapped[JenisDana] = mapped_column(Enum(JenisDana), nullable=False, index=True)
    metode_pembayaran: Mapped[MetodePembayaran] = mapped_column(
        Enum(MetodePembayaran), nullable=False
    )
    no_rekening: Mapped[str | None] = mapped_column(String(50), nullable=True)
    nama_bank: Mapped[str | None] = mapped_column(String(60), nullable=True)
    nominal: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False)
    tgl_transaksi: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    keterangan: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[StatusTransaksi] = mapped_column(
        Enum(StatusTransaksi),
        default=StatusTransaksi.DRAFT,
        nullable=False,
        index=True,
    )
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    donatur: Mapped[Donatur] = relationship(back_populates="penerimaan")

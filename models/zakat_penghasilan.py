from decimal import Decimal
from sqlalchemy import Numeric, SmallInteger, BigInteger, Boolean, Text, DateTime, func
from sqlalchemy.dialects.postgresql import ENUM
from extensions import db
from utils.validators import VALID_MODE

mode_perhitungan_enum = ENUM(
    *VALID_MODE, name="mode_perhitungan", schema="public", create_type=False
)


class ZakatPenghasilan(db.Model):
    __tablename__ = "zakat_penghasilan"
    __table_args__ = {"schema": "public"}

    id = db.Column(BigInteger, primary_key=True)
    tahun_periode = db.Column(SmallInteger, nullable=False)
    bulan_periode = db.Column(SmallInteger, nullable=False)
    mode_perhitungan = db.Column(mode_perhitungan_enum, nullable=False, server_default="BRUTO")

    gaji_pokok = db.Column(Numeric(15, 2), nullable=False, server_default="0")
    penghasilan_lain = db.Column(Numeric(15, 2), nullable=False, server_default="0")
    pengurang_kebutuhan_pokok = db.Column(Numeric(15, 2), nullable=False, server_default="0")
    pengurang_hutang_jatuh_tempo = db.Column(Numeric(15, 2), nullable=False, server_default="0")

    harga_emas_per_gram = db.Column(Numeric(15, 2), nullable=False, server_default="2440000.00")
    nisab_gram = db.Column(Numeric(6, 2), nullable=False, server_default="85.00")
    tarif_persen = db.Column(Numeric(5, 2), nullable=False, server_default="2.50")

    memenuhi_nisab = db.Column(Boolean, nullable=False, server_default="false")
    nominal_zakat = db.Column(Numeric(15, 2), nullable=False, server_default="0")
    catatan = db.Column(Text, nullable=True)

    dibuat_pada = db.Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    diperbarui_pada = db.Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    def to_dict(self) -> dict:
        def num(val):
            return float(val) if isinstance(val, Decimal) else val

        penghasilan_kotor = (self.gaji_pokok or Decimal(0)) + (self.penghasilan_lain or Decimal(0))
        pengurang = (self.pengurang_kebutuhan_pokok or Decimal(0)) + (
            self.pengurang_hutang_jatuh_tempo or Decimal(0)
        )
        penghasilan_bersih = max(Decimal(0), penghasilan_kotor - pengurang)
        nisab_bulanan = round(
            ((self.harga_emas_per_gram or Decimal(0)) * (self.nisab_gram or Decimal(0))) / Decimal(12),
            2,
        )

        return {
            "id": self.id,
            "tahun_periode": self.tahun_periode,
            "bulan_periode": self.bulan_periode,
            "mode_perhitungan": self.mode_perhitungan,
            "gaji_pokok": num(self.gaji_pokok),
            "penghasilan_lain": num(self.penghasilan_lain),
            "pengurang_kebutuhan_pokok": num(self.pengurang_kebutuhan_pokok),
            "pengurang_hutang_jatuh_tempo": num(self.pengurang_hutang_jatuh_tempo),
            "penghasilan_kotor": num(penghasilan_kotor),
            "penghasilan_bersih": num(penghasilan_bersih),
            "harga_emas_per_gram": num(self.harga_emas_per_gram),
            "nisab_gram": num(self.nisab_gram),
            "nisab_bulanan": num(nisab_bulanan),
            "tarif_persen": num(self.tarif_persen),
            "memenuhi_nisab": self.memenuhi_nisab,
            "nominal_zakat": num(self.nominal_zakat),
            "catatan": self.catatan,
            "dibuat_pada": self.dibuat_pada.isoformat() if self.dibuat_pada else None,
            "diperbarui_pada": self.diperbarui_pada.isoformat() if self.diperbarui_pada else None,
        }
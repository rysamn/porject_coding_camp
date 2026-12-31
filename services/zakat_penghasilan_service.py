from decimal import Decimal
from sqlalchemy import func
from sqlalchemy.exc import DataError, IntegrityError
from extensions import db
from models.zakat_penghasilan import ZakatPenghasilan
from services.zakat_calculator_service import ZakatCalculatorService
from utils.validators import parse_decimal, parse_int, parse_mode


class ServiceError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class ZakatPenghasilanService:
    DEFAULTS = {
        "mode_perhitungan": "BRUTO",
        "gaji_pokok": Decimal("0.00"),
        "penghasilan_lain": Decimal("0.00"),
        "pengurang_kebutuhan_pokok": Decimal("0.00"),
        "pengurang_hutang_jatuh_tempo": Decimal("0.00"),
        "harga_emas_per_gram": Decimal("2440000.00"),
        "nisab_gram": Decimal("85.00"),
        "tarif_persen": Decimal("2.50"),
    }

    DECIMAL_RULES = {
        "gaji_pokok": (Decimal("0"), None, False),
        "penghasilan_lain": (Decimal("0"), None, False),
        "pengurang_kebutuhan_pokok": (Decimal("0"), None, False),
        "pengurang_hutang_jatuh_tempo": (Decimal("0"), None, False),
        "harga_emas_per_gram": (Decimal("0"), None, True),
        "nisab_gram": (Decimal("0"), None, True),
        "tarif_persen": (Decimal("0"), Decimal("100"), False),
    }

    @classmethod
    def list_items(cls, tahun: int | None = None, bulan: int | None = None) -> list[ZakatPenghasilan]:
        query = ZakatPenghasilan.query
        if tahun is not None:
            query = query.filter(ZakatPenghasilan.tahun_periode == tahun)
        if bulan is not None:
            query = query.filter(ZakatPenghasilan.bulan_periode == bulan)

        return query.order_by(
            ZakatPenghasilan.tahun_periode.desc(),
            ZakatPenghasilan.bulan_periode.desc(),
            ZakatPenghasilan.id.desc(),
        ).all()

    @classmethod
    def get_by_id(cls, item_id: int) -> ZakatPenghasilan:
        item = db.session.get(ZakatPenghasilan, item_id)
        if not item:
            raise ServiceError("Data tidak ditemukan", status_code=404)
        return item

    @classmethod
    def create_item(cls, payload: dict) -> ZakatPenghasilan:
        if not isinstance(payload, dict):
            raise ServiceError("Body JSON tidak valid atau kosong.", status_code=400)

        item = ZakatPenghasilan()
        try:
            cls._apply_payload(item, payload, is_create=True)
            db.session.add(item)
            db.session.commit()
            return item
        except ValueError as err:
            db.session.rollback()
            raise ServiceError(str(err), status_code=400)
        except IntegrityError:
            db.session.rollback()
            raise ServiceError(
                "Data gagal disimpan karena melanggar constraint database (misal duplikat periode).",
                status_code=409,
            )
        except DataError:
            db.session.rollback()
            raise ServiceError("Format atau nilai data tidak sesuai dengan kolom database.", status_code=400)

    @classmethod
    def update_item(cls, item_id: int, payload: dict) -> ZakatPenghasilan:
        if not isinstance(payload, dict) or not payload:
            raise ServiceError("Body JSON tidak valid atau kosong.", status_code=400)

        item = cls.get_by_id(item_id)
        try:
            cls._apply_payload(item, payload, is_create=False)
            item.diperbarui_pada = func.now()
            db.session.commit()
            return item
        except ValueError as err:
            db.session.rollback()
            raise ServiceError(str(err), status_code=400)
        except IntegrityError:
            db.session.rollback()
            raise ServiceError(
                "Data gagal diperbarui karena melanggar constraint database (misal duplikat periode).",
                status_code=409,
            )
        except DataError:
            db.session.rollback()
            raise ServiceError("Format atau nilai data tidak sesuai dengan kolom database.", status_code=400)

    @classmethod
    def delete_item(cls, item_id: int) -> int:
        item = cls.get_by_id(item_id)
        try:
            db.session.delete(item)
            db.session.commit()
            return item_id
        except IntegrityError:
            db.session.rollback()
            raise ServiceError(
                "Data tidak dapat dihapus karena masih berelasi dengan data lain.",
                status_code=409,
            )

    @classmethod
    def _apply_payload(cls, item: ZakatPenghasilan, data: dict, is_create: bool) -> None:
        if is_create and ("tahun_periode" not in data or "bulan_periode" not in data):
            raise ValueError("tahun_periode dan bulan_periode wajib diisi.")

        if "tahun_periode" in data:
            item.tahun_periode = parse_int(data["tahun_periode"], "tahun_periode", 1900, 2100)
        if "bulan_periode" in data:
            item.bulan_periode = parse_int(data["bulan_periode"], "bulan_periode", 1, 12)

        if "mode_perhitungan" in data:
            item.mode_perhitungan = parse_mode(data["mode_perhitungan"])
        elif is_create:
            item.mode_perhitungan = cls.DEFAULTS["mode_perhitungan"]

        for field, (min_v, max_v, strict) in cls.DECIMAL_RULES.items():
            if field in data:
                setattr(item, field, parse_decimal(data[field], field, min_v, max_v, strict))
            elif is_create:
                setattr(item, field, cls.DEFAULTS[field])

        if "catatan" in data:
            catatan = data["catatan"]
            if catatan is not None and not isinstance(catatan, str):
                raise ValueError("catatan harus berupa teks atau null.")
            item.catatan = catatan

        hasil = ZakatCalculatorService.hitung(
            mode_perhitungan=item.mode_perhitungan,
            gaji_pokok=item.gaji_pokok or Decimal("0.00"),
            penghasilan_lain=item.penghasilan_lain or Decimal("0.00"),
            pengurang_kebutuhan_pokok=item.pengurang_kebutuhan_pokok or Decimal("0.00"),
            pengurang_hutang_jatuh_tempo=item.pengurang_hutang_jatuh_tempo or Decimal("0.00"),
            harga_emas_per_gram=item.harga_emas_per_gram or Decimal("0.00"),
            nisab_gram=item.nisab_gram or Decimal("0.00"),
            tarif_persen=item.tarif_persen or Decimal("0.00"),
        )
        item.memenuhi_nisab = hasil.memenuhi_nisab
        item.nominal_zakat = hasil.nominal_zakat
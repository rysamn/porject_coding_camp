from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP

TWO_DECIMALS = Decimal("0.01")


@dataclass
class HasilPerhitunganZakat:
    penghasilan_kotor: Decimal
    penghasilan_bersih: Decimal
    nisab_bulanan: Decimal
    memenuhi_nisab: bool
    nominal_zakat: Decimal


class ZakatCalculatorService:
    @staticmethod
    def hitung(
        mode_perhitungan: str,
        gaji_pokok: Decimal,
        penghasilan_lain: Decimal,
        pengurang_kebutuhan_pokok: Decimal,
        pengurang_hutang_jatuh_tempo: Decimal,
        harga_emas_per_gram: Decimal,
        nisab_gram: Decimal,
        tarif_persen: Decimal,
    ) -> HasilPerhitunganZakat:
        penghasilan_kotor = gaji_pokok + penghasilan_lain
        pengurang = pengurang_kebutuhan_pokok + pengurang_hutang_jatuh_tempo
        penghasilan_bersih = max(Decimal("0.00"), penghasilan_kotor - pengurang)



        dasar_zakat = penghasilan_kotor if mode_perhitungan == "BRUTO" else penghasilan_bersih

        nisab_bulanan = ((harga_emas_per_gram * nisab_gram) / Decimal(12)).quantize(
            TWO_DECIMALS, rounding=ROUND_HALF_UP
        )

        memenuhi_nisab = dasar_zakat >= nisab_bulanan
        if memenuhi_nisab:
            nominal_zakat = (dasar_zakat * tarif_persen / Decimal(100)).quantize(
                TWO_DECIMALS, rounding=ROUND_HALF_UP
            )
        else:
            nominal_zakat = Decimal("0.00")

        return HasilPerhitunganZakat(
            penghasilan_kotor=penghasilan_kotor,
            penghasilan_bersih=penghasilan_bersih,
            nisab_bulanan=nisab_bulanan,
            memenuhi_nisab=memenuhi_nisab,
            nominal_zakat=nominal_zakat,
        )
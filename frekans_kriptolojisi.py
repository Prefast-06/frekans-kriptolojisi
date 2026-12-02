import hashlib
import hmac
import json
import math
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass
class KapsulPaket:
    paket_id: int
    zaman_damgasi: float
    frekans_adimi: int
    kapsul_hash: str
    sifreli_veri: List[int]
    matematiksel_verisi: List[float]
    sistem_sabit_verisi: Dict[str, Any]
    onarma_kayitlari: List[str] = field(default_factory=list)


class FrekansKriptolojisiMotoru:
    """
    Kağıttaki akışı modellediğimiz çekirdek yapı:
    - Veri girişi ve kapsüllü şifreleme
    - Başlangıç -> Dönüşüm -> Matematiksel kripto kodu ve sistem verisi
    - Hata/sapma durumunda sıfırlama, hedef satır düzeltme ve otomatik dönüşüm
    - Zamansal kripto, dinamik veri entegrasyonu ve kendini yenileme
    """

    def __init__(self, ana_tohum: str = "FREKANS_CEKIRDEK_2026", baz_frekans: float = 432.0):
        self.ana_tohum = ana_tohum
        self.baz_frekans = baz_frekans
        self.sayac = 0
        self.son_durum_imzasi = ""

    def _zamansal_anahtar_uret(self, adim: int, zaman_damgasi: float, ek_baglam: str) -> bytes:
        # Zamansal kripto + dinamik veri entegrasyonu için türetilmiş anahtar
        zaman_dilimi = int(zaman_damgasi // 5)
        bilesen = f"{self.ana_tohum}|{adim}|{zaman_dilimi}|{ek_baglam}".encode("utf-8")
        return hashlib.sha256(bilesen).digest()

    def _frekans_katsayilari(self, adim: int, zaman_damgasi: float) -> List[float]:
        # Matematiksel kripto kodu ve sistemin işleyeceği sayısal/frekans dizisi
        katsayilar = []
        for i in range(6):
            faz = (self.baz_frekans + (adim * 13.5) + (i * 7.25)) * math.sin((zaman_damgasi % 60) + i + 1)
            deger = round(abs(faz) + (adim * 0.1) + 1.0, 4)
            katsayilar.append(deger)
        return katsayilar

    def veri_isle_ve_kapsulle(self, ham_veri: Any, sabit_parametre: str = "SABIT_MOD_01") -> KapsulPaket:
        # 1. Veri girişi ve kapsülleme
        self.sayac += 1
        adim = self.sayac
        zaman_damgasi = time.time()

        ham_metin = json.dumps(ham_veri, ensure_ascii=False, sort_keys=True) if not isinstance(ham_veri, str) else ham_veri
        anahtar = self._zamansal_anahtar_uret(adim, zaman_damgasi, ham_metin)

        # 2. Başlangıç -> Dönüşüm -> Şifreli veri
        sifreli_baytlar: List[int] = []
        for idx, ch in enumerate(ham_metin.encode("utf-8")):
            maske = anahtar[idx % len(anahtar)]
            sifreli_baytlar.append(ch ^ maske)

        # 3. Matematiksel kripto kodu ve sistemin işleyeceği sabit/matematiksel veri
        matematiksel_verisi = self._frekans_katsayilari(adim, zaman_damgasi)
        sistem_sabit_verisi = {
            "sabit_etiket": sabit_parametre,
            "kapsul_kodu": f"FK-{adim:04d}-{int(zaman_damgasi) % 10000}",
            "aktif_frekans_hz": round(self.baz_frekans + (adim * 3.14), 2),
        }

        # 4. Kapsül bütünlük mührü
        kapsul_payload = json.dumps(
            {
                "adim": adim,
                "zaman": zaman_damgasi,
                "sifreli": sifreli_baytlar,
                "mat": matematiksel_verisi,
                "sabit": sistem_sabit_verisi,
            },
            sort_keys=True,
        ).encode("utf-8")
        kapsul_hash = hmac.new(anahtar, kapsul_payload, hashlib.sha256).hexdigest()

        paket = KapsulPaket(
            paket_id=adim,
            zaman_damgasi=zaman_damgasi,
            frekans_adimi=adim,
            kapsul_hash=kapsul_hash,
            sifreli_veri=sifreli_baytlar,
            matematiksel_verisi=matematiksel_verisi,
            sistem_sabit_verisi=sistem_sabit_verisi,
            onarma_kayitlari=["KAPSUL_OLUSTURULDU"],
        )
        self.son_durum_imzasi = kapsul_hash
        return paket

    def cozumle(self, paket: KapsulPaket, ham_baglam_ipucu: str = "") -> str:
        # Mevcut anahtar ile çözme denemesi
        anahtar = self._zamansal_anahtar_uret(paket.frekans_adimi, paket.zaman_damgasi, ham_baglam_ipucu)
        cozulen_baytlar = bytes(
            bayt ^ anahtar[idx % len(anahtar)] for idx, bayt in enumerate(paket.sifreli_veri)
        )
        return cozulen_baytlar.decode("utf-8", errors="replace")

    def tehdit_ve_sapma_yonetimi(
        self,
        paket: KapsulPaket,
        hedef_satir_indeksi: int = 0,
        tehdit_algilandi: bool = False,
        yeni_sabit_veri: str = "YENILENMIS_SABIT",
    ) -> KapsulPaket:
        """
        - Herhangi bir sorun/sapma varsa ilgili kodun sıfırlanması
        - Hedef satırın şifreleme/maske ile düzeltilmesi
        - Tehdit anında şifreli verinin otomatik dönüştürülmesi ve kendini yenileme
        """
        paket.onarma_kayitlari.append("SAPMA_KONTROLU_BASLADI")

        # Hedef satır / eleman üzerinde bozulma veya sapma varsa sıfırla ve düzelt
        if 0 <= hedef_satir_indeksi < len(paket.matematiksel_verisi):
            eski_deger = paket.matematiksel_verisi[hedef_satir_indeksi]
            duzeltilmis_deger = round(abs(eski_deger) + (paket.frekans_adimi * 0.25) + 1.0, 4)
            paket.matematiksel_verisi[hedef_satir_indeksi] = duzeltilmis_deger
            paket.onarma_kayitlari.append(
                f"HEDEF_SATIR_DUZELTILDI[index={hedef_satir_indeksi}, {eski_deger} -> {duzeltilmis_deger}]"
            )
        else:
            paket.onarma_kayitlari.append("KOD_SIFIRLANDI_VARSAYILAN_MATRISE_DONULDU")
            paket.matematiksel_verisi = self._frekans_katsayilari(paket.frekans_adimi, time.time())

        # Tehdit veya yön sapması varsa: kendini yenile + yön saptır + şifreli veriyi otomatik dönüştür
        if tehdit_algilandi:
            self.ana_tohum = f"{self.ana_tohum}#YENILE_{paket.frekans_adimi}_{int(time.time())}"
            self.baz_frekans = round(((self.baz_frekans * 1.07) % 900.0) + 100.0, 2)
            paket.zaman_damgasi = time.time()

            yeni_anahtar = self._zamansal_anahtar_uret(
                paket.frekans_adimi, paket.zaman_damgasi, yeni_sabit_veri
            )

            # Mevcut şifreli diziyi yeni anahtar ve yön saptırma kaymasıyla otomatik dönüştür
            yon_kaymasi = (paket.frekans_adimi * 7) % max(1, len(paket.sifreli_veri))
            donusmus_liste = paket.sifreli_veri[yon_kaymasi:] + paket.sifreli_veri[:yon_kaymasi]
            paket.sifreli_veri = [
                (bayt ^ yeni_anahtar[i % len(yeni_anahtar)]) ^ 0x5A
                for i, bayt in enumerate(donusmus_liste)
            ]

            paket.sistem_sabit_verisi["sabit_etiket"] = yeni_sabit_veri
            paket.sistem_sabit_verisi["aktif_frekans_hz"] = self.baz_frekans
            paket.sistem_sabit_verisi["yon_durumu"] = "YON_SAPTIRILDI_VE_YENILENDI"

            yeni_muhur = hmac.new(
                yeni_anahtar,
                json.dumps(paket.sifreli_veri).encode("utf-8"),
                hashlib.sha256,
            ).hexdigest()
            paket.kapsul_hash = yeni_muhur
            self.son_durum_imzasi = yeni_muhur

            paket.onarma_kayitlari.append("TEHDIT_OTOMATIK_DONUSUM_VE_KENDINI_YENILEME_TAMAM")

        return paket


if __name__ == "__main__":
    motor = FrekansKriptolojisiMotoru()

    # 1. Veri girişi -> kapsülleme -> matematiksel kripto kodu ve sabit veri
    girdi = {"mesaj": "Kritik komut dizisi", "seviye": "alfa"}
    paket = motor.veri_isle_ve_kapsulle(girdi, sabit_parametre="SABIT_GIRIS_A")

    print("=== 1. ILK KAPSUL PAKETI ===")
    print("Paket ID:", paket.paket_id)
    print("Kapsul Hash:", paket.kapsul_hash[:24] + "...")
    print("Sifreli Veri (ilk 10):", paket.sifreli_veri[:10])
    print("Matematiksel Veri:", paket.matematiksel_verisi)
    print("Sistem Sabit Verisi:", paket.sistem_sabit_verisi)

    # 2. Sapma / tehdit durumunda sıfırlama, hedef satır düzeltme ve otomatik dönüşüm
    onarılmis_paket = motor.tehdit_ve_sapma_yonetimi(
        paket,
        hedef_satir_indeksi=2,
        tehdit_algilandi=True,
        yeni_sabit_veri="YENILENMIS_GUVENLI_SABIT",
    )

    print("\n=== 2. ONARIM VE OTOMATIK DONUSUM SONRASI ===")
    print("Yeni Kapsul Hash:", onarılmis_paket.kapsul_hash[:24] + "...")
    print("Donusmus Sifreli Veri (ilk 10):", onarılmis_paket.sifreli_veri[:10])
    print("Guncel Matematiksel Veri:", onarılmis_paket.matematiksel_verisi)
    print("Guncel Sistem Sabit Verisi:", onarılmis_paket.sistem_sabit_verisi)
    print("Adim Kayitlari:", onarılmis_paket.onarma_kayitlari)
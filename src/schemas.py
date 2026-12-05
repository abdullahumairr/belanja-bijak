from typing import List, Literal
from pydantic import BaseModel, Field, model_validator


class AuditKlaimItem(BaseModel):
    teks_atau_visual_klaim: str = Field(
        description="Klaim teks atau elemen visual pada kemasan yang diaudit."
    )
    status_klaim: Literal["Terbukti", "Klaim Samar", "Menyesatkan"] = Field(
        description="Penilaian kejujuran klaim berdasarkan bukti nyata di kemasan."
    )
    penjelasan_bukti: str = Field(
        description="Alasan singkat 1-2 kalimat berdasarkan sertifikasi, bahan aktif, atau kode kemasan."
    )


class BuktiPendukung(BaseModel):
    sertifikasi_ekolabel: str = Field(
        description="Sertifikasi lingkungan pihak ketiga (misal: 'Tidak tercantum ekolabel' atau 'FSC / Ekolabel Indonesia')."
    )
    izin_edar_dan_halal: str = Field(
        description="Nomor izin edar resmi (KEMENKES PKD / BPOM / SNI) dan status Halal."
    )
    bahan_aktif_utama: str = Field(
        description="Bahan aktif utama yang tercantum beserta catatan dampaknya secara ringkas."
    )
    kode_kemasan: str = Field(
        description="Kode daur ulang plastik (misal: '1 - PET', '2 - HDPE', atau '7 - OTHER') dan evaluasi daur ulangnya."
    )


class ProdukAlternatif(BaseModel):
    nama_produk: str = Field(
        description="Nama merek & produk alternatif lokal Indonesia yang lebih ramah lingkungan atau kemasannya mudah didaur ulang/isi ulang."
    )
    kata_kunci_gambar: str = Field(
        description="Kata kunci pencarian foto kemasan produk yang spesifik tanpa tanda kurung."
    )
    keunggulan_lingkungan: str = Field(
        description="Mengapa formula produk ini lebih ramah lingkungan dibanding produk yang dipindai."
    )
    jenis_kemasan: str = Field(
        description="Keunggulan kemasan produk alternatif (misal: botol HDPE #2 daur ulang, jerigen isi ulang)."
    )


class RincianSkor(BaseModel):
    kejujuran_klaim: int = Field(
        ge=0,
        le=35,
        description="Skor 0-35: Kesesuaian klaim lingkungan dengan fakta (30-35 jika jujur/tanpa klaim hijau palsu; 17-29 jika klaim samar; 0-16 jika greenwashing menyesatkan).",
    )
    kemasan_daur_ulang: int = Field(
        ge=0,
        le=30,
        description="Skor 0-30: Kemudahan daur ulang atau sistem guna ulang kemasan (24-30 guna ulang/kaca/logam/mono-plastik PET/HDPE/PP; 12-23 plastik standar; 0-11 multilayer/sachet #7 OTHER/PVC/PS sulit didaur ulang).",
    )
    transparansi_bahan: int = Field(
        ge=0,
        le=20,
        description="Skor 0-20: Keterbukaan & keamanan bahan aktif/komposisi sesuai regulasi Indonesia.",
    )
    legalitas_sertifikasi: int = Field(
        ge=0,
        le=15,
        description="Skor 0-15: Kelengkapan izin edar resmi BPOM/KEMENKES PKD/SNI, Halal, dan ekolabel.",
    )


class AuditGreenwashing(BaseModel):
    nama_produk: str = Field(
        description="Nama singkat produk, merek, dan ukuran netto."
    )
    status_keamanan: Literal[
        "AMAN & MUDAH DIDAUR ULANG",
        "WASPADA KEMASAN / KLAIM SAMAR",
        "TERINDIKASI GREENWASHING",
    ] = Field(
        description="Vonis utama apakah produk aman dari praktik greenwashing sekaligus memiliki kemasan berkelanjutan."
    )
    sub_kategori: Literal[
        "Ramah Lingkungan & Daur Ulang",
        "Jujur & Kemasan Daur Ulang",
        "Jujur, Kemasan Sulit Didaur Ulang",
        "Klaim Hijau Tanpa Bukti Cukup",
        "Greenwashing Aktif",
    ] = Field(
        description="Klasifikasi spesifik posisi produk."
    )
    rincian_skor: RincianSkor
    skor_kejujuran_hijau: int = Field(
        ge=0,
        le=100,
        description="Total skor akhir (0-100) hasil penjumlahan 4 komponen rincian_skor.",
    )
    kesimpulan_utama: str = Field(
        description="Penjelasan tegas 2 kalimat yang mengevaluasi kejujuran klaim sekaligus dampak daur ulang kemasannya."
    )
    daftar_audit_klaim: List[AuditKlaimItem] = Field(
        description="Daftar 2-4 poin audit klaim teks maupun visual pada kemasan."
    )
    bukti_pendukung: BuktiPendukung
    saran_alternatif: List[ProdukAlternatif] = Field(
        default_factory=list,
        description="Berikan 2-3 alternatif lokal Indonesia yang lebih ramah lingkungan atau mudah didaur ulang HANYA jika total skor di bawah 75. Wajib kosongkan [] jika skor >= 75.",
    )

    @model_validator(mode="after")
    def enforce_scoring_consistency(self) -> "AuditGreenwashing":
        kode_text = self.bukti_pendukung.kode_kemasan.lower()
        hard_to_recycle_tokens = (
            "7 - other",
            "7-other",
            "#7",
            "kode 7",
            "other",
            "multilayer",
            "sachet",
            "3 - pvc",
            "pvc",
            "6 - ps",
            "styrofoam",
            "sulit didaur ulang",
        )
        is_hard_to_recycle = any(tok in kode_text for tok in hard_to_recycle_tokens)

        if is_hard_to_recycle:
            self.rincian_skor.kemasan_daur_ulang = min(
                self.rincian_skor.kemasan_daur_ulang, 10
            )

        total = (
            self.rincian_skor.kejujuran_klaim
            + self.rincian_skor.kemasan_daur_ulang
            + self.rincian_skor.transparansi_bahan
            + self.rincian_skor.legalitas_sertifikasi
        )

        # Kunci skor maksimal 69 jika kemasan sulit didaur ulang agar tidak lolos zona hijau
        if is_hard_to_recycle or self.rincian_skor.kemasan_daur_ulang <= 11:
            total = min(total, 69)

        self.skor_kejujuran_hijau = max(0, min(100, total))

        if self.skor_kejujuran_hijau >= 75:
            self.status_keamanan = "AMAN & MUDAH DIDAUR ULANG"
            if self.sub_kategori not in (
                "Ramah Lingkungan & Daur Ulang",
                "Jujur & Kemasan Daur Ulang",
            ):
                self.sub_kategori = "Jujur & Kemasan Daur Ulang"
            self.saran_alternatif = []
        elif self.skor_kejujuran_hijau >= 50:
            self.status_keamanan = "WASPADA KEMASAN / KLAIM SAMAR"
            if is_hard_to_recycle or self.rincian_skor.kemasan_daur_ulang <= 11:
                self.sub_kategori = "Jujur, Kemasan Sulit Didaur Ulang"
            else:
                self.sub_kategori = "Klaim Hijau Tanpa Bukti Cukup"
            self.saran_alternatif = self.saran_alternatif[:3]
        else:
            self.status_keamanan = "TERINDIKASI GREENWASHING"
            self.sub_kategori = "Greenwashing Aktif"
            self.saran_alternatif = self.saran_alternatif[:3]

        return self
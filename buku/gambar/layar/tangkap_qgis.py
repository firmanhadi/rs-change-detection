"""Tangkapan QGIS 3.44 untuk buku. Dijalankan DI DALAM QGIS lewat --code.

Perintah lengkapnya ada di README.md, bagian "Menangkap QGIS". Menu, tombol,
dan dialog digerakkan seperti pembaca menggerakkannya (QAction, QTest); setiap
potret adalah widget.grab() dari jendela QGIS yang sungguhan.
"""

import glob
import os
import time
import traceback

from qgis.core import QgsProject, QgsRectangle
from qgis.gui import QgsColorButton  # noqa: F401 (supaya sip mengenali tombol warna)
from qgis.PyQt.QtCore import QMimeData, QModelIndex, QPoint, QPointF, Qt, QTimer, QUrl
from qgis.PyQt.QtGui import QColor, QDragEnterEvent, QDropEvent
from qgis.PyQt.QtTest import QTest
from qgis.PyQt.QtWidgets import (QAbstractButton, QApplication, QCheckBox, QComboBox,
                                 QDialog, QDockWidget, QDoubleSpinBox, QGroupBox, QLabel,
                                 QLineEdit, QListWidget, QScrollArea, QTreeView, QWidget)
from qgis.utils import iface

KERJA = os.environ["EC_KERJA"]
MENTAH = os.environ["EC_MENTAH"]
MODE = os.environ["EC_MODE"]
TAHUN = [2000, 2010, 2017, 2023]          # riwayat-hutan-kalteng/stats.json
LOG = open(os.environ["EC_LOG"], "w")
win = iface.mainWindow()
app = QApplication.instance()


def catat(*a):
    print(time.strftime("%H:%M:%S"), *a, file=LOG, flush=True)


catat("skrip mulai", os.getpid(), MODE)


def tunggu(ms):
    QTest.qWait(ms)


def polos(t):
    return t.replace("&", "")


def ke_kiri(w):
    """Gulung isi dialog ke tepi kiri, supaya labelnya tampak."""
    if isinstance(w, QDialog):
        for a in w.findChildren(QScrollArea):
            a.horizontalScrollBar().setValue(0)


def potret(w, nama):
    ke_kiri(w)
    tunggu(300)
    g = w.grab()
    g.save(os.path.join(MENTAH, nama + ".png"))
    catat("potret", nama, g.width(), g.height(), "rasio", round(g.width() / w.width(), 3))


def letak(w, induk, nama=""):
    """Catat kotak sebuah widget dalam piksel gambar, untuk anotasi."""
    ke_kiri(induk)
    s = induk.grab().width() / induk.width()
    p = w.mapTo(induk, QPoint(0, 0))
    catat("letak", nama or w.objectName(), [round(v * s) for v in (
        p.x(), p.y(), p.x() + w.width(), p.y() + w.height())])


def menu(*jalur):
    """Cari QAction lewat teks menunya persis, seperti yang dibaca pembaca."""
    daftar = win.menuBar().actions()
    for i, teks in enumerate(jalur):
        cocok = [a for a in daftar if polos(a.text()) == teks]
        if not cocok:
            raise LookupError(f"{teks!r} tidak ada di {[polos(a.text()) for a in daftar]}")
        if i == len(jalur) - 1:
            catat("menu ada:", " > ".join(jalur))
            return cocok[0]
        cocok[0].menu().aboutToShow.emit()
        daftar = cocok[0].menu().actions()


def tombol(induk, teks):
    ada = [b for b in induk.findChildren(QAbstractButton)
           if b.isVisible() and polos(b.text()) == teks]
    if not ada:
        raise LookupError(f"tombol {teks!r} tidak ada")
    return ada[0]


def klik(w):
    QTest.mouseClick(w, Qt.LeftButton)
    tunggu(300)


def ketik(w, teks):
    w.setFocus()
    w.selectAll()
    QTest.keyClicks(w, teks)
    tunggu(200)


def pilih(combo, teks):
    i = combo.findText(teks)
    if i < 0:
        raise LookupError(f"{teks!r} tidak ada di "
                          f"{[combo.itemText(k) for k in range(combo.count())]}")
    combo.setCurrentIndex(i)
    combo.activated.emit(i)
    tunggu(600)


def isi_dialog(d):
    """Catat label, tombol, dan combo yang tampak: bahan mencocokkan teks buku."""
    catat("dialog", type(d).__name__, repr(d.windowTitle()), d.width(), d.height())
    catat("  label ", [polos(x.text())[:60] for x in d.findChildren(QLabel)
                       if x.isVisible() and x.text()])
    catat("  tombol", [polos(x.text()) for x in d.findChildren(QAbstractButton)
                       if x.isVisible() and x.text()])
    catat("  combo ", [(x.objectName(), x.currentText()) for x in d.findChildren(QComboBox)
                       if x.isVisible()])


def dalam_modal(buka, kerja, jeda=1200):
    """Buka dialog modal, lalu kerjakan isinya selagi dialog itu terbuka."""
    galat = []

    def jalan():
        d = app.activeModalWidget()
        try:
            if d is None:
                raise LookupError("dialog tidak terbuka")
            kerja(d)
        except Exception:
            catat(traceback.format_exc())
            galat.append("kerja di dialog gagal")
            if d:
                potret(d, "galat-dialog")
                d.reject()
        beres.append(1)
    beres = []
    QTimer.singleShot(jeda, jalan)
    buka()
    for _ in range(150):
        if beres:
            break
        tunggu(200)
    tunggu(200)
    if galat:
        raise RuntimeError(galat[0])


def dok(judul):
    return [d for d in win.findChildren(QDockWidget) if d.windowTitle() == judul][0]


def jendela(l=1000, t=680, lapisan=290):
    win.showNormal()
    win.resize(l, t)
    tunggu(300)
    win.resizeDocks([dok("Layers")], [lapisan], Qt.Horizontal)
    tunggu(300)


def render(ms=600):
    k = iface.mapCanvas()
    k.refresh()
    for _ in range(40):
        tunggu(200)
        if not k.isDrawing():
            break
    tunggu(ms)


def titik_baris(nama):
    """Titik tengah baris lapisan di panel Layers."""
    v = iface.layerTreeView()
    m = v.model()
    for r in range(m.rowCount()):
        ix = m.index(r, 0)
        if m.data(ix) == nama:
            return v, v.visualRect(ix).center()
    raise LookupError(nama)


def klik_dua_lapisan(nama):
    v, p = titik_baris(nama)
    QTest.mouseClick(v.viewport(), Qt.LeftButton, Qt.NoModifier, p)
    QTest.mouseDClick(v.viewport(), Qt.LeftButton, Qt.NoModifier, p)


def tab_sifat(d, nama):
    daftar = [x for x in d.findChildren(QListWidget) if x.objectName() == "mOptionsListWidget"][0]
    semua = [daftar.item(i).text() for i in range(daftar.count())]
    if nama not in semua:
        raise LookupError(f"tab {nama!r} tidak ada di {semua}")
    daftar.setCurrentRow(semua.index(nama))
    tunggu(500)


# --- Membaca hasil ---------------------------------------------------------

def tif_konawe():
    return glob.glob(os.path.join(KERJA, "konawe-mpc", "*.tif"))[0]


def buka_raster(berkas, potret_nama=None):
    """Layer > Add Layer > Add Raster Layer…, isi, Add, Close."""
    menu("Layer", "Add Layer", "Add Raster Layer…").trigger()
    tunggu(1500)
    d = [w for w in app.topLevelWidgets()
         if w.isVisible() and isinstance(w, QDialog) and "Data Source" in w.windowTitle()][0]
    d.resize(860, 560)
    e = [x for x in d.findChildren(QLineEdit) if x.isVisible()
         and type(x.parent()).__name__ == "QgsFileWidget"][0]
    ketik(e, berkas)
    QTest.keyClick(e, Qt.Key_Tab)
    tunggu(500)
    isi_dialog(d)
    if potret_nama:
        e.setCursorPosition(len(berkas))
        for w, n in ((e, "berkas"), (tombol(d, "Add"), "Add"), (tombol(d, "Close"), "Close")):
            letak(w, d, n)
        potret(d, potret_nama)
    klik(tombol(d, "Add"))
    tunggu(1200)
    klik(tombol(d, "Close"))
    render()


def bab04a():
    catat("judul awal", win.windowTitle())
    menu("Project", "New").trigger()
    tunggu(800)
    catat("judul", win.windowTitle())
    jendela()
    for j in ("Browser", "Layers"):
        letak(dok(j), win, j)
    letak(iface.mapCanvas(), win, "kanvas")
    menu("View", "Panels")
    potret(win, "04-06-qgis-kosong")
    buka_raster(tif_konawe(), "04-07-qgis-raster")
    catat("lapisan", [x.name() for x in QgsProject.instance().mapLayers().values()])
    letak(dok("Layers"), win, "Layers")
    letak(iface.mapCanvas(), win, "kanvas")
    potret(win, "04-08-qgis-abu")


def pseudocolor(d, potret_nama=None):
    """Symbology: Singleband pseudocolor, -0.6 sampai 0.6, RdYlGn, Apply."""
    tab_sifat(d, "Symbology")
    isi_dialog(d)
    pilih(d.findChild(QComboBox, "mRenderTypeComboBox"), "Singleband pseudocolor")
    tunggu(800)
    mn, mx = d.findChild(QLineEdit, "mMinLineEdit"), d.findChild(QLineEdit, "mMaxLineEdit")
    catat("min/maks bawaan", mn.text(), mx.text())
    for e, t in ((mn, "-0.6"), (mx, "0.6")):
        ketik(e, t)
        QTest.keyClick(e, Qt.Key_Tab)
        tunggu(300)
    ramp = [w for w in d.findChildren(QAbstractButton)
            if w.metaObject().className() == "QgsColorRampButton" and w.isVisible()][0]
    m = ramp.menu()
    m.aboutToShow.emit()
    catat("menu Color ramp", [polos(a.text()) for a in m.actions() if a.text()])
    semua = [a for a in m.actions() if polos(a.text()) == "All Color Ramps"][0].menu()
    semua.aboutToShow.emit()
    [a for a in semua.actions() if polos(a.text()) == "RdYlGn"][0].trigger()
    tunggu(800)
    klik(tombol(d, "Apply"))
    tunggu(1000)
    isi_dialog(d)
    catat("min/maks sesudah Apply", mn.text(), mx.text())
    if potret_nama:
        letak(d.findChild(QComboBox, "mRenderTypeComboBox"), d, "render type")
        for w, n in ((mn, "min"), (mx, "maks"), (ramp, "ramp")):
            letak(w, d, n)
        for n in ("Apply", "OK"):
            letak(tombol(d, n), d, n)
        potret(d, potret_nama)


def bab04b():
    menu("Project", "New").trigger()
    jendela()
    buka_raster(tif_konawe())
    nama = os.path.basename(tif_konawe())[:-4]

    def warnai(d):
        d.resize(1080, 640)
        tunggu(300)
        pseudocolor(d, "04-09-qgis-symbology")
        klik(tombol(d, "OK"))
    dalam_modal(lambda: klik_dua_lapisan(nama), warnai)
    render()
    letak(dok("Layers"), win, "Layers")
    letak(iface.mapCanvas(), win, "kanvas")
    potret(win, "04-10-qgis-warna")

    # Langkah 9: Coordinate, perbesar, Identify Features
    jendela(1250, 700, 270)
    kotak = [e for e in win.statusBar().findChildren(QLineEdit)
             if type(e.parent()).__name__ == "QgsStatusBarCoordinatesWidget"
             or "oord" in e.objectName() + e.parent().objectName()]
    catat("kotak koordinat", [(e.objectName(), e.parent().objectName()) for e in kotak])
    e = kotak[0]
    k = iface.mapCanvas()
    for x in range(100, 300, 20):           # kotaknya melebar begitu tetikus lewat kanvas
        QTest.mouseMove(k.viewport(), QPoint(x, x))
        tunggu(30)
    for teks in ("122.2350,-3.3505", "-3.3505,122.2350"):    # proyek EPSG:4326
        ketik(e, teks)
        QTest.keyClick(e, Qt.Key_Return)
        render(300)
        catat("diketik", teks, "-> pusat x, y =", k.center().x(), k.center().y())
    k.zoomScale(2500)
    render()
    menu("View", "Identify Features").trigger()
    tunggu(300)
    QTest.mouseClick(k.viewport(), Qt.LeftButton, Qt.NoModifier, k.viewport().rect().center())
    tunggu(1500)
    d = dok("Identify Results")
    d.findChildren(QTreeView)[0].setColumnWidth(0, 150)
    pohon = [t for t in d.findChildren(QTreeView) if t.isVisible()][0]

    def baris(it, dalam=0):
        catat("  " * dalam + "id:", it.text(0), "|", it.text(1))
        for i in range(it.childCount()):
            baris(it.child(i), dalam + 1)
    for i in range(pohon.topLevelItemCount()):
        baris(pohon.topLevelItem(i))
    catat("panel identify mengambang", d.isFloating(), d.width(), d.height())
    win.resizeDocks([d], [380], Qt.Horizontal)
    render()
    letak(d, win, "identify")
    letak(e, win, "koordinat")
    letak(k, win, "kanvas")
    potret(win, "04-11-qgis-identify")
    d.close()
    menu("Project", "Save As…")
    catat("simpan proyek:", QgsProject.instance().write(os.path.join(KERJA, "konawe.qgz")))


def opasitas(d, persen, potret_nama=None):
    """Tab Transparency: isi kotak persen di kanan penggeser Global Opacity."""
    tab_sifat(d, "Transparency")
    catat("grup", [g.title() for g in d.findChildren(QGroupBox) if g.isVisible()])
    o = [w for w in d.findChildren(QWidget) if w.isVisible()
         and w.metaObject().className() == "QgsOpacityWidget"][0]
    kotak = o.findChildren(QDoubleSpinBox)[0]
    kotak.setFocus()
    kotak.selectAll()
    QTest.keyClicks(kotak, str(persen))
    QTest.keyClick(kotak, Qt.Key_Tab)
    tunggu(300)
    isi_dialog(d)
    if potret_nama:
        letak(o, d, "opacity")
        letak(tombol(d, "OK"), d, "OK")
        potret(d, potret_nama)


def osm():
    """Browser > XYZ Tiles > klik dua kali OpenStreetMap."""
    v = [t for t in dok("Browser").findChildren(QTreeView) if t.isVisible()][0]
    m = v.model()

    def cari(induk, teks):
        for r in range(m.rowCount(induk)):
            ix = m.index(r, 0, induk)
            if m.data(ix) == teks:
                return ix
        raise LookupError((teks, [m.data(m.index(r, 0, induk)) for r in range(m.rowCount(induk))]))
    xyz = cari(QModelIndex(), "XYZ Tiles")
    v.expand(xyz)
    tunggu(600)
    ix = cari(xyz, "OpenStreetMap")
    v.scrollTo(ix, v.PositionAtCenter)
    tunggu(200)
    p = v.visualRect(ix).center()
    QTest.mouseClick(v.viewport(), Qt.LeftButton, Qt.NoModifier, p)
    QTest.mouseDClick(v.viewport(), Qt.LeftButton, Qt.NoModifier, p)
    tunggu(1000)
    v.horizontalScrollBar().setValue(0)
    catat("urutan lapisan:", urutan())
    s = 2.0833
    q = v.viewport().mapTo(win, v.visualRect(ix).topLeft())
    catat("letak baris OSM", [round(q.x() * s), round(q.y() * s)])


def urutan():
    return [n.name() for n in QgsProject.instance().layerTreeRoot().findLayers()]


def menu_lapisan(nama, teks):
    """Klik kanan lapisan, lalu pilih butir menu dengan teks persis itu."""
    v, p = titik_baris(nama)
    QTest.mouseClick(v.viewport(), Qt.LeftButton, Qt.NoModifier, p)
    m = v.menuProvider().createContextMenu()
    ada = [polos(a.text()) for a in m.actions() if a.text()]
    catat("menu klik kanan", nama, ada)
    [a for a in m.actions() if polos(a.text()) == teks][0].trigger()
    tunggu(500)


def jatuhkan(berkas):
    """Seret berkas dari Finder/File Explorer ke jendela QGIS (peristiwa drop Qt)."""
    mime = QMimeData()
    mime.setUrls([QUrl.fromLocalFile(berkas)])
    p = iface.mapCanvas().mapTo(win, iface.mapCanvas().rect().center())
    e = QDragEnterEvent(p, Qt.CopyAction, mime, Qt.LeftButton, Qt.NoModifier)
    app.sendEvent(win, e)
    catat("drop diterima", e.isAccepted())
    app.sendEvent(win, QDropEvent(QPointF(p), Qt.CopyAction, mime, Qt.LeftButton, Qt.NoModifier))
    tunggu(1500)
    catat("lapisan", urutan())


def bab04c():
    iface.addProject(os.path.join(KERJA, "konawe.qgz"))
    jendela(1000, 680, 300)
    nama = os.path.basename(tif_konawe())[:-4]
    menu_lapisan(nama, "Zoom to Layer(s)")
    iface.layerTreeView().collapseAll()
    osm()
    if urutan()[-1] != "OpenStreetMap":
        menu_lapisan("OpenStreetMap", "Move to Bottom")
    catat("urutan akhir:", urutan())
    iface.layerTreeView().collapseAll()
    render(3000)

    def pudar(d):
        d.resize(900, 600)
        tunggu(300)
        opasitas(d, 60, "04-13-qgis-opacity")
        klik(tombol(d, "OK"))
    letak(dok("Browser"), win, "Browser")
    letak(dok("Layers"), win, "Layers")
    letak(iface.mapCanvas(), win, "kanvas")
    potret(win, "04-12-qgis-osm")
    dalam_modal(lambda: klik_dua_lapisan(nama), pudar)
    render(2500)
    potret(win, "04-12b-qgis-pudar")


# --- Raster berkelas: Paletted/Unique values -------------------------------

def paletted(d, warna, label=None, potret_nama=None):
    tab_sifat(d, "Symbology")
    pilih(d.findChild(QComboBox, "mRenderTypeComboBox"), "Paletted/Unique values")
    klik(tombol(d, "Classify"))
    tunggu(800)
    isi_dialog(d)
    v = [t for t in d.findChildren(QTreeView) if t.isVisible() and t.model()
         and t.model().columnCount() == 3][0]
    m = v.model()
    catat("kolom", [m.headerData(c, Qt.Horizontal) for c in range(3)], "baris",
          [m.data(m.index(r, 0)) for r in range(m.rowCount())])
    # Warna dan label lewat model tabelnya, sama dengan yang diubah klik dua kali
    for r, w in enumerate(warna):
        m.setData(m.index(r, 1), QColor(w), Qt.EditRole)
        if label:
            m.setData(m.index(r, 2), label[r], Qt.EditRole)
    tunggu(500)
    if potret_nama:
        letak(d.findChild(QComboBox, "mRenderTypeComboBox"), d, "render type")
        letak(v, d, "tabel")
        letak(tombol(d, "Classify"), d, "Classify")
        letak(tombol(d, "OK"), d, "OK")
        potret(d, potret_nama)


def bab10():
    menu("Project", "New").trigger()
    jendela(1000, 680, 300)
    jatuhkan(os.path.join(KERJA, "riwayat-hutan-kalteng", "forest_loss.tif"))
    render()
    letak(dok("Layers"), win, "Layers")
    letak(iface.mapCanvas(), win, "kanvas")
    potret(win, "10-02-qgis-awal")

    def atur(d):
        d.resize(1080, 640)
        tab_sifat(d, "Transparency")
        isi_dialog(d)
        catat("grup", [g.title() for g in d.findChildren(QGroupBox) if g.isVisible()])
        c = [x for x in d.findChildren(QCheckBox) if x.isVisible()]
        catat("centang", [(polos(x.text()), x.isChecked()) for x in c])
        nd = [x for x in c if polos(x.text()).startswith("NoData value")][0]
        nd.click()
        tunggu(200)
        catat("sesudah klik", nd.isChecked())
        e = d.findChild(QLineEdit, "leNoDataValue")
        ketik(e, "255")
        letak(nd, d, "nodata")
        letak(e, d, "tambahan")
        letak(tombol(d, "Apply"), d, "Apply")
        potret(d, "10-03-qgis-nodata")
        klik(tombol(d, "Apply"))
        paletted(d, ["#1a9850", "#ffffb2", "#feb24c", "#f03b20", "#800026"],
                 ["Tidak hilang"] + [f"Hilang, terlihat {t}" for t in TAHUN],
                 "10-04-qgis-kelas")
        klik(tombol(d, "OK"))
    dalam_modal(lambda: klik_dua_lapisan("forest_loss"), atur)
    render()
    potret(win, "10-05-qgis-akhir")


def bab12():
    menu("Project", "New").trigger()
    jendela(1000, 680, 300)
    f = glob.glob(os.path.join(KERJA, "banjir-demak", "flood_flood_*.tif"))[0]
    nama = os.path.basename(f)[:-4]
    buka_raster(f)
    potret(win, "12-00-qgis-awal")

    def atur(d):
        d.resize(1080, 640)
        paletted(d, ["#0057ff"], None, "12-00b-qgis-kelas")
        opasitas(d, 60)
        klik(tombol(d, "OK"))
    dalam_modal(lambda: klik_dua_lapisan(nama), atur)
    osm()
    if urutan()[-1] != "OpenStreetMap":
        menu_lapisan("OpenStreetMap", "Move to Bottom")
    k = iface.mapCanvas()
    k.zoomByFactor(0.45)
    render(4000)
    letak(dok("Layers"), win, "Layers")
    letak(k, win, "kanvas")
    catat("batas", k.extent().toString(4), "CRS", QgsProject.instance().crs().authid())
    potret(win, "12-01-qgis-banjir")


# --- Vektor: Categorized dan garis tanpa isian -----------------------------

def kategori(d, kolom, potret_nama=None, hapus_kosong=False, gaya=None):
    """Single Symbol -> Categorized, Value, Classify; gaya(n) mengatur simbol baris n."""
    tab_sifat(d, "Symbology")
    c = [x for x in d.findChildren(QComboBox) if x.isVisible() and x.findText("Categorized") >= 0][0]
    catat("bawaan", c.currentText(), "| pilihan", [c.itemText(i) for i in range(c.count())])
    pilih(c, "Categorized")
    tunggu(500)
    isi_dialog(d)
    e = d.findChild(QWidget, "mExpressionWidget")
    nilai = e.findChildren(QComboBox)[0]
    catat("isi Value", [nilai.itemText(i) for i in range(nilai.count())])
    nilai.setCurrentIndex([nilai.itemText(i).strip() for i in range(nilai.count())].index(kolom))
    nilai.activated.emit(nilai.currentIndex())
    tunggu(300)
    klik(tombol(d, "Classify"))
    tunggu(1000)
    v = d.findChild(QTreeView, "viewCategories")
    v.setColumnWidth(1, 150)
    m = v.model()

    def isi():
        return [[m.data(m.index(r, k)) for k in (1, 2)] for r in range(m.rowCount())]
    catat("kolom", [m.headerData(k, Qt.Horizontal) for k in range(m.columnCount())], isi())
    if hapus_kosong:
        r = [i for i, b in enumerate(isi()) if b[0] == "all other values"][0]
        v.selectionModel().clearSelection()
        QTest.mouseClick(v.viewport(), Qt.LeftButton, Qt.NoModifier,
                         v.visualRect(m.index(r, 1)).center())
        b = d.findChild(QAbstractButton, "btnDeleteCategories")
        catat("tombol hapus", b.toolTip(), b.text())
        klik(b)
        catat("sesudah dihapus", isi())
    if gaya:
        for r in range(m.rowCount()):
            p = v.visualRect(m.index(r, 0)).center()

            def klik_dua(p=p):
                QTest.mouseClick(v.viewport(), Qt.LeftButton, Qt.NoModifier, p)
                QTest.mouseDClick(v.viewport(), Qt.LeftButton, Qt.NoModifier, p)

            def isi_simbol(s, r=r):
                isi_dialog(s)
                gaya(s, isi()[r][0])
                klik(tombol(s, "OK"))
            dalam_modal(klik_dua, isi_simbol)
    if potret_nama:
        letak(c, d, "jenis")
        letak(e, d, "value")
        letak(v, d, "tabel")
        letak(tombol(d, "Classify"), d, "Classify")
        letak(tombol(d, "OK"), d, "OK")
        potret(d, potret_nama)


def garis_saja(s, warna, tebal=None, potret_nama=None):
    """Klik Simple Fill, lalu Fill style: No Brush dan Stroke color."""
    t = s.findChild(QTreeView, "layersTree")
    m = t.model()
    akar = m.index(0, 0)
    catat("pohon simbol", m.data(akar), [m.data(m.index(r, 0, akar)) for r in range(m.rowCount(akar))])
    t.setCurrentIndex(m.index(0, 0, akar))
    tunggu(700)
    pilih(s.findChild(QComboBox, "mFillStyleComboBox") or
          [c for c in s.findChildren(QComboBox) if c.isVisible() and c.findText("No Brush") >= 0][0],
          "No Brush")
    b = [w for w in s.findChildren(QWidget) if w.isVisible()
         and w.metaObject().className() == "QgsColorButton"]
    catat("tombol warna", [w.objectName() for w in b])
    b = [w for w in b if "troke" in w.objectName()][0]
    b.setColor(QColor(warna))
    if tebal:
        k = [w for w in s.findChildren(QDoubleSpinBox) if w.isVisible()
             and "idth" in w.objectName()][0]
        k.setFocus()
        k.selectAll()
        QTest.keyClicks(k, str(tebal))
        QTest.keyClick(k, Qt.Key_Tab)
    tunggu(400)
    isi_dialog(s)
    if potret_nama:
        letak(t, s, "pohon")
        potret(s, potret_nama)


def bab13():
    menu("Project", "New").trigger()
    jendela(1000, 640, 260)
    menu("Layer", "Add Layer", "Add Delimited Text Layer…").trigger()
    tunggu(1200)
    d = [w for w in app.topLevelWidgets()
         if w.isVisible() and isinstance(w, QDialog) and "Data Source" in w.windowTitle()][0]
    d.resize(1000, 800)
    e = [x for x in d.findChildren(QLineEdit) if x.isVisible()
         and x.parent().metaObject().className() == "QgsFileWidget"][0]
    ketik(e, os.path.join(KERJA, "populasi-jawa", "pop_cells.csv"))
    QTest.keyClick(e, Qt.Key_Tab)
    tunggu(2500)
    isi_dialog(d)
    catat("grup", [g.title() for g in d.findChildren(QGroupBox) if g.isVisible()])
    catat("terpilih", [polos(b.text()) for b in d.findChildren(QAbstractButton)
                       if b.isVisible() and b.isCheckable() and b.isChecked()])
    # "The CRS must be selected": buka Geometry Definition, lalu pilih CRS-nya
    geo = [x for x in d.findChildren(QGroupBox) if x.title() == "Geometry Definition"][0]
    geo.setProperty("collapsed", False)
    tunggu(800)
    isi_dialog(geo)
    crs = d.findChild(QWidget, "crsGeometry").findChildren(QComboBox)[0]
    catat("pilihan CRS", [crs.itemText(i) for i in range(crs.count())],
          "| Add aktif:", tombol(d, "Add").isEnabled())
    pilih(crs, [crs.itemText(i) for i in range(crs.count()) if "EPSG:4326" in crs.itemText(i)][0])
    tunggu(500)
    catat("CRS", crs.currentText(), "| Add aktif:", tombol(d, "Add").isEnabled())
    letak(geo, d, "Geometry Definition")
    letak(crs, d, "CRS")
    e.setCursorPosition(len(e.text()))
    for n in ("cmbXField", "cmbYField", "crsGeometry", "tblSample"):
        w = d.findChild(QWidget, n)
        if w and w.isVisible():
            letak(w, d, n)
    letak(e, d, "File name")
    letak(tombol(d, "Add"), d, "Add")
    potret(d, "13-02-qgis-csv")
    klik(tombol(d, "Add"))
    tunggu(1500)
    klik(tombol(d, "Close"))
    render()

    def atur(d):
        d.resize(1000, 640)
        kategori(d, "class", "13-03a-qgis-kategori")
        klik(tombol(d, "OK"))
    dalam_modal(lambda: klik_dua_lapisan("pop_cells"), atur)
    render(1500)
    letak(dok("Layers"), win, "Layers")
    letak(iface.mapCanvas(), win, "kanvas")
    potret(win, "13-03-qgis-kelas")


def bab15():
    menu("Project", "New").trigger()
    jendela(1000, 680, 300)
    f = glob.glob(os.path.join(KERJA, "deforestasi-contoh", "*_dndvi_*.tif"))[0]
    jatuhkan(f)

    def warnai(d):
        d.resize(1080, 640)
        pseudocolor(d)
        klik(tombol(d, "OK"))
    dalam_modal(lambda: klik_dua_lapisan(os.path.basename(f)[:-4]), warnai)
    petak = "new-openings_Konawe_Utara"
    jatuhkan(os.path.join(KERJA, "bukaan-konawe", petak + ".geojson"))
    warna = {"pit_like": "#d95f00", "other_clearing": "#0050c8"}

    def atur(d):
        d.resize(1000, 640)

        def gaya(s, nilai):
            garis_saja(s, warna[nilai], 0.5,
                       "15-03-qgis-simple-fill" if nilai == "pit_like" else None)
        kategori(d, "kind", "15-02-qgis-kategori", hapus_kosong=True, gaya=gaya)
        klik(tombol(d, "OK"))
    dalam_modal(lambda: klik_dua_lapisan(petak), atur)
    iface.layerTreeView().layerTreeModel()
    menu_lapisan(petak, "Zoom to Layer(s)")
    render(1000)
    letak(dok("Layers"), win, "Layers")
    letak(iface.mapCanvas(), win, "kanvas")
    potret(win, "15-04-qgis-tumpang")

    jendela(1250, 700, 270)
    lap = iface.activeLayer()
    satu = sorted(lap.getFeatures(), key=lambda x: -x.geometry().area())[0]
    k = iface.mapCanvas()
    kotak = satu.geometry().boundingBox()
    kotak.scale(3)
    k.setExtent(kotak)
    render()
    menu("View", "Identify Features").trigger()
    p = k.mapSettings().mapToPixel().transform(satu.geometry().pointOnSurface().asPoint())
    QTest.mouseClick(k.viewport(), Qt.LeftButton, Qt.NoModifier, QPoint(int(p.x()), int(p.y())))
    tunggu(1500)
    d = dok("Identify Results")
    pohon = [t for t in d.findChildren(QTreeView) if t.isVisible()][0]
    pohon.setColumnWidth(0, 170)
    catat("atribut", [(a.name(), v) for a, v in zip(lap.fields(), satu.attributes())])
    win.resizeDocks([d], [400], Qt.Horizontal)
    render()
    letak(d, win, "identify")
    letak(k, win, "kanvas")
    potret(win, "15-05-qgis-identify")
    d.close()


def bab40():
    menu("Project", "New").trigger()
    jendela(1000, 680, 300)
    f = glob.glob(os.path.join(KERJA, "proyek-temayang", "*.tif"))[0]
    nama = os.path.basename(f)[:-4]
    buka_raster(f)
    jatuhkan(os.path.join(KERJA, "proyek-temayang", "wilayah.geojson"))
    osm()
    if urutan()[-1] != "OpenStreetMap":
        menu_lapisan("OpenStreetMap", "Move to Bottom")
    catat("urutan akhir", urutan())

    def warnai(d):
        d.resize(1080, 640)
        pseudocolor(d)
        opasitas(d, 50)
        klik(tombol(d, "OK"))
    dalam_modal(lambda: klik_dua_lapisan(nama), warnai)

    def batas(d):
        d.resize(1000, 640)
        tab_sifat(d, "Symbology")
        garis_saja(d, "#000000", 0.7)
        klik(tombol(d, "OK"))
    dalam_modal(lambda: menu_lapisan("wilayah", "Properties…"), batas)
    menu_lapisan(nama, "Zoom to Layer(s)")
    k = iface.mapCanvas()
    k.setExtent(QgsRectangle(111.838, -7.400, 111.940, -7.345))
    render(4000)
    letak(dok("Layers"), win, "Layers")
    letak(k, win, "kanvas")
    potret(win, "40-02-qgis")


def selesai():
    QgsProject.instance().setDirty(False)
    catat("selesai")
    LOG.flush()
    os._exit(0)      # app.quit() membuat QGIS mogok saat menutup diri (kode 139)


def mulai():
    for nama in MODE.split(","):
        catat("=====", nama)
        QgsProject.instance().setDirty(False)
        try:
            globals()[nama]()
        except Exception:
            catat(traceback.format_exc())
            potret(win, "galat-" + nama)
    selesai()


QTimer.singleShot(1500, mulai)
QTimer.singleShot(int(os.environ.get("EC_BATAS", "60")) * 1000,
                  lambda: (catat("BATAS WAKTU", app.activeModalWidget()), os._exit(3)))

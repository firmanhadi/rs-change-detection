"""Dijalankan DI DALAM QGIS (qgis --code), tanpa jendela di layar.

Lihat tangkap_12_14_qgis.py, yang menyiapkan profil kosong dan memanggilnya.
Potret diambil dari jendela QGIS yang sungguhan (widget.grab()).
"""

import glob
import os
import traceback

from qgis.core import (QgsCategorizedSymbolRenderer, QgsCoordinateReferenceSystem,
                       QgsCoordinateTransform, QgsMarkerSymbol, QgsPalettedRasterRenderer,
                       QgsPointXY, QgsProject, QgsRasterLayer, QgsRectangle,
                       QgsRendererCategory, QgsVectorLayer)
from qgis.gui import QgsFileWidget
from qgis.PyQt.QtCore import QEvent, QPoint, Qt, QTimer
from qgis.PyQt.QtGui import QColor
from qgis.PyQt.QtTest import QTest
from qgis.PyQt.QtWidgets import (QApplication, QComboBox, QDialog, QDockWidget, QLineEdit,
                                 QToolBar)
from qgis.utils import iface

KERJA = os.environ["EC_KERJA"]
MENTAH = os.environ["EC_MENTAH"]
MODE = os.environ["EC_MODE"]
LOG = open(os.environ["EC_LOG"], "w")

win = iface.mainWindow()
app = QApplication.instance()


def catat(*a):
    print(*a, file=LOG, flush=True)


def tunggu(ms):
    QTest.qWait(ms)


def potret(w, nama):
    w.repaint()
    tunggu(300)
    gbr = w.grab()
    gbr.save(os.path.join(MENTAH, nama + ".png"))
    catat("potret", nama, gbr.width(), gbr.height())


def siapkan_jendela(tampil=("Layers",)):
    win.showNormal()
    win.resize(1100, 700)
    for d in win.findChildren(QDockWidget):
        if d.objectName() not in tampil:
            d.close()
    for t in win.findChildren(QToolBar):
        if t.objectName() not in ("mFileToolBar", "mMapNavToolBar", "mAttributesToolBar"):
            t.hide()
    iface.messageBar().clearWidgets()
    lay = win.findChild(QDockWidget, "Layers")
    lay.show()
    win.resizeDocks([lay], [280], Qt.Horizontal)
    tunggu(500)


def render(ms=1500):
    k = iface.mapCanvas()
    k.refreshAllLayers()
    k.waitWhileRendering()
    tunggu(ms)
    iface.messageBar().clearWidgets()


def osm():
    """Peta dasar OpenStreetMap, sama dengan Browser > XYZ Tiles > OpenStreetMap."""
    lap = QgsRasterLayer(
        "type=xyz&url=https://tile.openstreetmap.org/{z}/{x}/{y}.png&zmax=19&zmin=0",
        "OpenStreetMap", "wms")
    QgsProject.instance().addMapLayer(lap)
    return lap


def ke_kanvas(titik_atau_kotak):
    tr = QgsCoordinateTransform(QgsCoordinateReferenceSystem("EPSG:4326"),
                                iface.mapCanvas().mapSettings().destinationCrs(),
                                QgsProject.instance())
    if isinstance(titik_atau_kotak, QgsRectangle):
        return tr.transformBoundingBox(titik_atau_kotak)
    return tr.transform(titik_atau_kotak)


def bab12():
    osm()
    QgsProject.instance().setCrs(QgsCoordinateReferenceSystem("EPSG:3857"))
    f = glob.glob(os.path.join(KERJA, "banjir-demak", "flood_flood_*.tif"))[0]
    lap = iface.addRasterLayer(f, "flood_flood_m6p85_110p79")
    lap.setRenderer(QgsPalettedRasterRenderer(lap.dataProvider(), 1, [
        QgsPalettedRasterRenderer.Class(1, QColor("#0057ff"), "1")]))
    lap.setOpacity(0.55)
    iface.layerTreeView().refreshLayerSymbology(lap.id())
    iface.mapCanvas().setExtent(ke_kanvas(QgsRectangle(110.755, -6.895, 110.865, -6.815)))
    render(9000)
    potret(win, "12-01-qgis-banjir")


def bab13():
    csv = os.path.join(KERJA, "populasi-jawa", "pop_cells.csv")
    iface.openDataSourceManagerPage("delimitedtext")
    tunggu(2500)
    dlg = [w for w in app.topLevelWidgets() if w.isVisible()
           and "Data Source Manager" in w.windowTitle()][0]
    dlg.resize(980, 720)
    berkas = [w for w in dlg.findChildren(QgsFileWidget) if w.isVisible()][0]
    berkas.setFilePath(csv)
    tunggu(2500)
    for c in dlg.findChildren(QComboBox):
        if c.isVisible():
            catat("pilihan", c.objectName(), c.currentText())
    potret(dlg, "13-02-qgis-csv")
    dlg.close()

    osm()
    uri = f"file://{csv}?delimiter=,&xField=lon&yField=lat&crs=EPSG:4326"
    lap = QgsVectorLayer(uri, "pop_cells", "delimitedtext")
    kelas = [("gained", "#1a7f5a"), ("lost", "#b0217a"), ("present", "#8a887f")]
    kat = []
    for v, w in kelas:
        s = QgsMarkerSymbol.createSimple({"name": "circle", "color": w, "size": "1.3",
                                          "outline_style": "no"})
        kat.append(QgsRendererCategory(v, s, v))
    lap.setRenderer(QgsCategorizedSymbolRenderer("class", kat))
    QgsProject.instance().addMapLayer(lap)
    QgsProject.instance().setCrs(QgsCoordinateReferenceSystem("EPSG:3857"))
    iface.mapCanvas().setExtent(ke_kanvas(QgsRectangle(105.0, -9.1, 114.7, -5.6)))
    iface.layerTreeView().expandAll()
    render(9000)
    potret(win, "13-03-qgis-kelas")


def bab14():
    lap = iface.addRasterLayer(os.path.join(KERJA, "panas-jakarta", "uhi_lst.tif"), "uhi_lst")
    iface.mapCanvas().setExtent(lap.extent())
    render()
    iface.setActiveLayer(lap)
    iface.actionIdentify().trigger()
    tunggu(500)
    k = iface.mapCanvas()
    p = k.mapSettings().mapToPixel().transform(QgsPointXY(106.83, -6.065))
    QTest.mouseClick(k.viewport(), Qt.LeftButton, Qt.NoModifier, QPoint(int(p.x()), int(p.y())))
    tunggu(2000)
    for d in win.findChildren(QDockWidget):
        if d.isVisible():
            catat("panel", d.objectName(), d.windowTitle())
            if "dentify" in d.windowTitle():
                d.setFloating(False)
                win.resizeDocks([d], [330], Qt.Horizontal)
    render()
    potret(win, "14-01-qgis-identify")


def mulai():
    try:
        siapkan_jendela()
        globals()[MODE]()
    except Exception:
        catat(traceback.format_exc())
    catat("selesai")
    QgsProject.instance().setDirty(False)
    os._exit(0)


QTimer.singleShot(3000, mulai)

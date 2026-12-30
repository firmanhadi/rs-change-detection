"""Menyiapkan tampilan QGIS untuk 40-proyek-mini.qmd. BELUM PERNAH DIJALANKAN.

Dijalankan DI DALAM QGIS (qgis --code qgis_bab40.py). Perlu variabel lingkungan
EC_KERJA (folder berisi proyek-temayang), EC_MENTAH (folder tujuan gambar) dan
EC_LOG. Lihat PERLU-DIAMBIL.md, bagian "Proyek akhir".
"""

import glob
import os
import traceback

from qgis.core import (QgsColorRampShader, QgsCoordinateReferenceSystem,
                       QgsCoordinateTransform, QgsFillSymbol, QgsProject, QgsRasterLayer,
                       QgsRasterShader, QgsRectangle, QgsSingleBandPseudoColorRenderer,
                       QgsStyle, QgsVectorLayer)
from qgis.PyQt.QtCore import Qt, QTimer
from qgis.PyQt.QtTest import QTest
from qgis.PyQt.QtWidgets import QDockWidget, QToolBar
from qgis.utils import iface

KERJA = os.path.join(os.environ["EC_KERJA"], "proyek-temayang")
LOG = open(os.environ["EC_LOG"], "w")
win = iface.mainWindow()


def kerja():
    win.showNormal()
    win.resize(1100, 700)
    for d in win.findChildren(QDockWidget):
        if d.objectName() != "Layers":
            d.close()
    for t in win.findChildren(QToolBar):
        if t.objectName() not in ("mFileToolBar", "mMapNavToolBar", "mAttributesToolBar"):
            t.hide()
    lay = win.findChild(QDockWidget, "Layers")
    lay.show()
    win.resizeDocks([lay], [270], Qt.Horizontal)

    pr = QgsProject.instance()
    pr.addMapLayer(QgsRasterLayer(
        "type=xyz&url=https://tile.openstreetmap.org/{z}/{x}/{y}.png&zmax=19&zmin=0",
        "OpenStreetMap", "wms"))
    r = QgsRasterLayer(glob.glob(os.path.join(KERJA, "*.tif"))[0], "water_dndwi_Temayang")
    ramp = QgsStyle.defaultStyle().colorRamp("RdYlGn")
    fungsi = QgsColorRampShader(-0.6, 0.6, ramp)
    fungsi.classifyColorRamp(5)
    sh = QgsRasterShader()
    sh.setRasterShaderFunction(fungsi)
    r.setRenderer(QgsSingleBandPseudoColorRenderer(r.dataProvider(), 1, sh))
    r.renderer().setClassificationMin(-0.6)
    r.renderer().setClassificationMax(0.6)
    r.setOpacity(0.5)
    pr.addMapLayer(r)
    v = QgsVectorLayer(os.path.join(KERJA, "wilayah.geojson"), "wilayah", "ogr")
    v.renderer().setSymbol(QgsFillSymbol.createSimple(
        {"style": "no", "outline_color": "black", "outline_width": "0.7"}))
    pr.addMapLayer(v)
    pr.setCrs(QgsCoordinateReferenceSystem("EPSG:3857"))
    k = iface.mapCanvas()
    k.setExtent(QgsCoordinateTransform(
        QgsCoordinateReferenceSystem("EPSG:4326"), pr.crs(), pr).transformBoundingBox(
            QgsRectangle(111.838, -7.400, 111.940, -7.345)))
    k.refreshAllLayers()
    QTest.qWait(12000)
    k.waitWhileRendering()
    iface.messageBar().clearWidgets()
    QTest.qWait(800)
    g = win.grab()
    g.save(os.path.join(os.environ["EC_MENTAH"], "40-02-qgis.png"))
    print("potret", g.width(), g.height(), file=LOG, flush=True)


def mulai():
    try:
        kerja()
    except Exception:
        print(traceback.format_exc(), file=LOG, flush=True)
    QgsProject.instance().setDirty(False)
    os._exit(0)


QTimer.singleShot(3000, mulai)

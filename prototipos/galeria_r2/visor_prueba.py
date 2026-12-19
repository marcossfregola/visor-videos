"""Copia aislada de prueba para el diseno Galeria/Detalle."""
import os
import sys
from pathlib import Path
from PySide6.QtCore import QEvent, Qt, QTimer, QUrl
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer
from PySide6.QtMultimediaWidgets import QVideoWidget
from PySide6.QtWidgets import (
    QApplication, QBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QSizePolicy, QSlider, QVBoxLayout, QWidget
)
from configuracion import _leer, _escribir
from visor_videos import VisorVideos, dimensiones_miniatura

BASE = Path(__file__).resolve().parent
CONFIG = str(BASE / "configuracion_prueba.json")
DB = str(BASE / "biblioteca.db")

class VisorPrueba(VisorVideos):
    def __init__(self):
        self._prueba_lista = False
        self._detalle = None
        self._vuelta = 0
        self._columnas = 1
        super().__init__(ruta_db=DB, ruta_config=CONFIG)
        self.setWindowTitle("Visor de Videos - Prueba")
        self.etiqueta_version.setText("Prueba R2 · Galería/Detalle | base B9.9")
        self._formato = (_leer(CONFIG) or {}).get("formato_galeria", "filas")
        if self._formato not in ("filas", "cuadricula"):
            self._formato = "filas"

        centro = self.centralWidget()
        self._arbol_panel = centro.widget(0)
        cuerpo = centro.widget(1).layout()
        barra = QHBoxLayout()
        self.bot_carpetas = QPushButton("Carpetas")
        self.bot_carpetas.setCheckable(True)
        self.bot_carpetas.toggled.connect(self._arbol_panel.setVisible)
        self._arbol_panel.hide()
        self.bot_galeria = QPushButton("Galería")
        self.bot_galeria.clicked.connect(self._volver)
        self.bot_filas = QPushButton("Filas anchas")
        self.bot_filas.clicked.connect(lambda: self._elegir("filas"))
        self.bot_grid = QPushButton("Cuadrícula")
        self.bot_grid.clicked.connect(lambda: self._elegir("cuadricula"))
        self.bot_detalle = QPushButton("Detalle del seleccionado")
        self.bot_detalle.clicked.connect(self._abrir_detalle)
        for boton in (self.bot_carpetas, self.bot_galeria, self.bot_filas, self.bot_grid, self.bot_detalle):
            barra.addWidget(boton)
        barra.addStretch()
        cuerpo.insertLayout(0, barra)

        self.detalle_panel = QWidget()
        self.detalle_panel.hide()
        video_layout = QVBoxLayout(self.detalle_panel)
        video_layout.setContentsMargins(0, 2, 0, 2)
        self.detalle_nombre = QLabel()
        video_layout.addWidget(self.detalle_nombre)
        self.video = QVideoWidget()
        self.video.setMinimumHeight(200)
        self.video.setMaximumHeight(420)
        self.video.setStyleSheet("background:#111821")
        video_layout.addWidget(self.video, 1)
        self.media = QMediaPlayer(self)
        self.audio = QAudioOutput(self)
        self.media.setAudioOutput(self.audio)
        self.media.setVideoOutput(self.video)
        controles = QHBoxLayout()
        self.bot_play = QPushButton("Reproducir / Pausar")
        self.bot_play.clicked.connect(self._play)
        controles.addWidget(self.bot_play)
        self.deslizador = QSlider(Qt.Horizontal)
        self.deslizador.sliderMoved.connect(self.media.setPosition)
        self.media.positionChanged.connect(self.deslizador.setValue)
        self.media.durationChanged.connect(lambda ms: self.deslizador.setRange(0, ms))
        controles.addWidget(self.deslizador, 1)
        self.bot_inicio = QPushButton("[I] Inicio")
        self.bot_fin = QPushButton("[O] Fin")
        self.bot_inicio.clicked.connect(lambda: self._extremo(True))
        self.bot_fin.clicked.connect(lambda: self._extremo(False))
        controles.addWidget(self.bot_inicio)
        controles.addWidget(self.bot_fin)
        self.detalle_estado = QLabel("Marcá Inicio y Fin para guardar un tramo.")
        controles.addWidget(self.detalle_estado)
        self.media.errorOccurred.connect(lambda *_: self.detalle_estado.setText(self.media.errorString()))
        video_layout.addLayout(controles)
        cuerpo.insertWidget(cuerpo.indexOf(self.splitter_organizacion), self.detalle_panel, 2)
        for tecla, inicio in (("I", True), ("O", False)):
            atajo = QShortcut(QKeySequence(tecla), self.detalle_panel)
            atajo.setContext(Qt.WidgetWithChildrenShortcut)
            atajo.activated.connect(lambda ini=inicio: self._extremo(ini))
        self._prueba_lista = True
        self.area.viewport().installEventFilter(self)
        self._timer_reflujo = QTimer(self)
        self._timer_reflujo.setSingleShot(True)
        self._timer_reflujo.timeout.connect(self._reflujo)
        self._mas_timer = QTimer(self)
        self._mas_timer.setSingleShot(True)
        self._mas_timer.timeout.connect(self._cargar_al_borde)
        self.area.verticalScrollBar().valueChanged.connect(lambda _v: self._mas_timer.start(80))
        self._actualizar_botones_galeria()
        self._reflujo()

    def eventFilter(self, objeto, evento):
        if (getattr(self, "_prueba_lista", False) and objeto is self.area.viewport()
                and evento.type() == QEvent.Resize and self._formato == "cuadricula"
                and self._detalle is None and self._columnas != self._cols()):
            self._timer_reflujo.start(0)
        return super().eventFilter(objeto, evento)

    def filtrar(self, texto):
        super().filtrar(texto)
        if self._prueba_lista:
            if self._detalle is not None and (
                    not any(t is self._detalle for _, t in self.tarjetas)
                    or texto.lower() not in self._detalle.nombre.lower()):
                self._volver()
            else:
                self._reflujo()

    def _cargar_al_borde(self):
        sb = self.area.verticalScrollBar()
        if (self._detalle is None and not self._pagina_pendiente and sb.maximum() > 0
                and sb.maximum() - sb.value() < 150 and self._total_catalogo is not None
                and len(self.tarjetas) < self._total_catalogo and not self.gestor.activo):
            self.cargar_mas()

    def _al_resultado_pagina(self, resultado):
        if self._lectura_obsoleta():
            self._pagina_pendiente = False
            self.tarea_pagina = None
            return
        self._pagina_pendiente = False
        self.tarea_pagina = None
        self._total_catalogo = resultado.get("total", self._total_catalogo)
        ids = {t._video_id for _, t in self.tarjetas}
        filas = [fila for fila in resultado.get("videos", []) if fila[8] not in ids]
        self._agregar_tarjetas(filas)
        self._encolar_resumen_para_lote(filas)
        self._programar_previews()
        self._actualizar_botones_carpeta()

    def _al_reproduccion_temporal_solicitada(self, tarjeta, instante):
        if tarjeta is self._detalle and self.media.duration() > 0:
            self.media.setPosition(round(instante * 1000))
            self.media.play()
            return
        super()._al_reproduccion_temporal_solicitada(tarjeta, instante)

    def _al_expansion_tarjeta(self, ident, expandida):
        super()._al_expansion_tarjeta(ident, expandida)
        if self._prueba_lista:
            # Primero dejan de estar ocultos los controles B9, luego se recalcula
            # la altura y se reserva una fila completa cuando corresponde.
            self._timer_reflujo.start(0)

    def _dimensionar_tarjeta(self, tarjeta, compacto=False, columnas=1):
        ancho, alto = dimensiones_miniatura()
        box = tarjeta._area_imagenes
        # QScrollArea.minimumSizeHint no refleja el alto de los QLabel fijos
        # dentro de su viewport. Reservar imagen completa mas barra horizontal.
        ancho_celda = max(55, (self.area.viewport().width() - 18 - 6 * columnas) // columnas - 25)
        ancho_foto = min(ancho, ancho_celda) if compacto else ancho
        original = getattr(tarjeta, "_miniatura_original", None)
        imagen = getattr(tarjeta, "_imagen_miniatura", None)
        if imagen is not None and original is not None and not original.isNull():
            if imagen.width() != ancho_foto or imagen.pixmap() is None or imagen.pixmap().width() > ancho_foto:
                imagen.setFixedWidth(ancho_foto)
                imagen.setPixmap(original.scaled(ancho_foto, alto, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        sin_foto = getattr(tarjeta, "_recuadro_sin_miniatura", None)
        if sin_foto is not None:
            sin_foto.setFixedWidth(ancho_foto)
        barra = box.horizontalScrollBar()
        box.setMinimumHeight(alto + barra.sizeHint().height() + 6)
        fila = tarjeta.layout().itemAt(0)
        superior = fila.sizeHint().height()
        margenes = tarjeta.layout().contentsMargins()
        extra = tarjeta._contenedor_exploracion
        if tarjeta._expandida:
            extra.layout().invalidate()
            extra.layout().activate()
            ampliada = max(extra.sizeHint().height(), extra.layout().sizeHint().height())
        else:
            ampliada = 0
        tarjeta.setMinimumHeight(superior + ampliada + margenes.top() + margenes.bottom()
                                 + (max(0, tarjeta.layout().spacing()) if ampliada else 0))
        tarjeta.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)

    def _al_resultado_previews(self, resultado):
        super()._al_resultado_previews(resultado)
        if self._prueba_lista and self._formato == "cuadricula":
            self._timer_reflujo.start(0)

    def _cols(self):
        return max(1, min(5, (self.area.viewport().width() - 14) // 260))

    def _actualizar_botones_galeria(self):
        for b, activo in ((self.bot_galeria, self._detalle is None),
                         (self.bot_grid, self._formato == "cuadricula"),
                         (self.bot_filas, self._formato == "filas")):
            b.setStyleSheet("font-weight: bold; color: #00695c;" if activo else "")
        self.bot_filas.setEnabled(self._detalle is None)
        self.bot_grid.setEnabled(self._detalle is None)
        self.bot_detalle.setEnabled(self._detalle is None)

    def _elegir(self, formato):
        if formato == self._formato:
            return
        visibles = [t for _, t in self.tarjetas if not t.isHidden()]
        sb = self.area.verticalScrollBar()
        ancla = next((t for t in visibles if t.geometry().bottom() >= sb.value()), None)
        margen = sb.value() - ancla.y() if ancla is not None else 0
        self._formato = formato
        datos = _leer(CONFIG) or {}
        datos["formato_galeria"] = formato
        _escribir(datos, CONFIG)
        self._actualizar_botones_galeria()
        self._reflujo()
        if ancla is not None:
            QTimer.singleShot(0, lambda: self._scroll_ancla(ancla, margen))

    def _scroll_ancla(self, tarjeta, margen):
        if any(t is tarjeta for _, t in self.tarjetas):
            self.area.verticalScrollBar().setValue(tarjeta.y() + margen)

    def _reflujo(self):
        lista = self.tarjetas
        cols = self._cols() if self._formato == "cuadricula" and self._detalle is None else 1
        self._columnas = cols
        grid = self.cuadricula
        while grid.count():
            grid.takeAt(0)
        for i in range(5):
            grid.setColumnStretch(i, int(i < cols))
        visible = 0
        for _, tarjeta in lista:
            mostrar = (tarjeta is self._detalle if self._detalle is not None
                       else self.busqueda.text().lower() in tarjeta.nombre.lower())
            compacto = self._formato == "cuadricula" and self._detalle is None
            fila = tarjeta.layout().itemAt(0).layout()
            viejo = fila.direction()
            nuevo = QBoxLayout.TopToBottom if compacto else QBoxLayout.LeftToRight
            if viejo != nuevo:
                fila.setDirection(nuevo)
                bloque = tarjeta._bloque_imagenes_widget
                fila.removeWidget(bloque)
                if compacto:
                    fila.insertWidget(1, bloque)
                else:
                    fila.addWidget(bloque, 1)
                for label in tarjeta._labels_campos[1:]:
                    label.setVisible(not compacto)
            tarjeta.setVisible(mostrar)
            if mostrar:
                ancho = cols if tarjeta._expandida and compacto else 1
                self._dimensionar_tarjeta(tarjeta, compacto, 1 if ancho == cols else cols)
                if ancho == cols and cols > 1 and visible % cols:
                    visible += cols - visible % cols
                grid.addWidget(tarjeta, visible // cols, visible % cols, 1, ancho)
                visible += ancho
        grid.setAlignment(Qt.AlignTop)
        grid.invalidate()
        grid.activate()
        self.contenedor.setMinimumHeight(grid.minimumSize().height())

    def _abrir_detalle(self):
        tarjeta = self._tarjeta_por_id(self._ancla_seleccion_id)
        if tarjeta is None or tarjeta.isHidden():
            tarjeta = next((t for _, t in self.tarjetas if not t.isHidden()), None)
        if tarjeta is None:
            self.statusBar().showMessage("No hay un video visible para abrir.", 3000)
            return
        ruta = self._ruta_video_de(tarjeta)
        if not ruta:
            self.statusBar().showMessage("No se encontro el archivo de video.", 3000)
            return
        self._vuelta = self.area.verticalScrollBar().value()
        self._estaba_expandida = tarjeta._expandida
        self._detalle = tarjeta
        self._inicio = None
        self.detalle_nombre.setText(tarjeta.nombre)
        self.detalle_estado.setText("Marcá Inicio y Fin para guardar un tramo.")
        self.media.setSource(QUrl.fromLocalFile(ruta))
        self.detalle_panel.show()
        tarjeta.expandir()
        self._reflujo()
        self.area.verticalScrollBar().setValue(0)
        self._actualizar_botones_galeria()

    def _play(self):
        if self.media.playbackState() == QMediaPlayer.PlayingState:
            self.media.pause()
        else:
            self.media.play()

    def _extremo(self, inicio):
        if self._detalle is None:
            return
        t = self.media.position() / 1000.0
        if inicio:
            self._inicio = t
            self.detalle_estado.setText(f"Inicio en {t:.2f} s")
            return
        if self._inicio is None or t <= self._inicio:
            self.detalle_estado.setText("Marcá un inicio anterior al fin.")
            return
        antes = len(self._detalle._segmentos)
        self._detalle._crear_segmento_normalizado(self._inicio, t)
        self.detalle_estado.setText(f"Tramo {self._inicio:.2f}–{t:.2f} s" if len(self._detalle._segmentos) > antes
                                   else "Verificá la duración y que no se superponga.")
        self._inicio = None

    def _volver(self):
        if self._detalle is None:
            return
        tarjeta = self._detalle
        self._detalle = None
        self.media.stop()
        self.media.setSource(QUrl())
        self.detalle_panel.hide()
        if any(t is tarjeta for _, t in self.tarjetas) and not self._estaba_expandida:
            tarjeta.colapsar()
        self._reflujo()
        self._actualizar_botones_galeria()
        QTimer.singleShot(0, lambda: self.area.verticalScrollBar().setValue(self._vuelta))

def crear_ventana():
    ventana = VisorPrueba()
    ventana.resize(1350, 850)
    return ventana

def main():
    app = QApplication(sys.argv)
    ventana = crear_ventana()
    ventana.show()
    return app.exec()

if __name__ == "__main__":
    sys.exit(main())


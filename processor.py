"""
Модуль для геообработки. Содержит логику валидации и выполнения операций.
"""

import os
import traceback
from qgis.core import (
    QgsVectorLayer, 
    QgsFeatureRequest, 
    QgsCoordinateReferenceSystem, 
    QgsWkbTypes,
    QgsMessageLog, 
    Qgis,
    QgsProcessingFeedback
)
from qgis.PyQt.QtWidgets import QMessageBox


class Processor:
    """Класс для геообработки. Не трогает интерфейс."""
    
    @staticmethod
    def process(params: dict):
        """
        Принимает параметры из диалога, валидирует их и выполняет обработку.
        """
        feedback = QgsProcessingFeedback()
        
        try:
            # --- 1. ВАЛИДАЦИЯ ВХОДНЫХ ДАННЫХ (согласно Практике №3) ---
            
            osm_dir = params.get('osm_dir', '').strip()
            adm_shp = params.get('adm_shp', '').strip()
            attribute = params.get('attribute', '').strip()
            value = params.get('value', '').strip()
            epsg_str = params.get('epsg', '').strip()
            result_dir = params.get('result_dir', '').strip()
            
            # Проверка папки OSM
            if not os.path.exists(osm_dir):
                raise ValueError(f"Папка OSM не существует: {osm_dir}")
            shp_files = [f for f in os.listdir(osm_dir) if f.endswith('.shp')]
            if not shp_files:
                raise ValueError(f"В папке OSM нет .shp файлов: {osm_dir}")
                
            # Проверка административного слоя
            adm_layer = QgsVectorLayer(adm_shp, "Admin", "ogr")
            if not adm_layer.isValid():
                raise ValueError(f"Не удалось открыть слой: {adm_shp}")
                
            # Проверка геометрии (должен быть полигон)
            if adm_layer.geometryType() != QgsWkbTypes.PolygonGeometry:
                raise ValueError("Административный слой должен содержать полигоны!")
                
            # Проверка поля атрибута
            field_names = [f.name() for f in adm_layer.fields()]
            if attribute not in field_names:
                raise ValueError(f"Поле '{attribute}' не найдено в слое. Доступные: {field_names}")
                
            # Проверка значения атрибута и выбор объекта
            request = QgsFeatureRequest().setFilterExpression(f'"{attribute}" = \'{value}\'')
            features = list(adm_layer.getFeatures(request))
            if len(features) != 1:
                raise ValueError(f"Найдено {len(features)} объектов вместо 1 по выражению: \"{attribute}\" = '{value}'")
                
            selected_feature = features[0]
            admin_geometry = selected_feature.geometry()
            
            # Проверка CRS административного слоя (совпадает ли с OSM?)
            # *Примечание: точную проверку CRS OSM слоев можно добавить при их загрузке*
            
            # Проверка EPSG
            try:
                epsg_code = int(epsg_str)
            except ValueError:
                raise ValueError(f"EPSG должен быть целым числом, получено: '{epsg_str}'")
                
            crs = QgsCoordinateReferenceSystem.fromEpsgId(epsg_code)
            if not crs.isValid():
                raise ValueError(f"Некорректный EPSG код: {epsg_code}")
                
            # Проверка выходной папки
            if not os.path.exists(result_dir):
                try:
                    os.makedirs(result_dir)
                except Exception as e:
                    raise ValueError(f"Не удалось создать папку результатов: {e}")
            if not os.access(result_dir, os.W_OK):
                raise ValueError(f"Папка результатов недоступна для записи: {result_dir}")

            # --- 2. ОСНОВНОЙ ПРОЦЕСС ОБРАБОТКИ ---
            
            feedback.pushInfo("Начинаю обработку данных...")
            feedback.setProgress(10)
            
            # Здесь должен быть твой цикл по shp файлам из osm_dir:
            # for i, shp_file in enumerate(shp_files):
            #     feedback.setProgress(10 + (i / len(shp_files)) * 80)
            #     ... логика clip + reproject + save ...
            
            feedback.setProgress(100)
            feedback.pushInfo("Обработка успешно завершена!")
            
            return True
            
        except Exception as e:
            # --- 3. ОБРАБОТКА ОШИБОК (согласно Практике №3) ---
            
            # Короткое сообщение для пользователя
            QMessageBox.critical(None, "Ошибка обработки", str(e))
            
            # Подробный лог для разработчика
            full_traceback = traceback.format_exc()
            QgsMessageLog.logMessage(full_traceback, "ClipReproject Plugin", Qgis.Critical)
            
            raise e
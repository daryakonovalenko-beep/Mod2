import pytest
from unittest.mock import MagicMock, patch, call
import os
from dip_reproject.processor import Processor  # <-- Адаптировано под твое имя!

class TestProcessorLoadLayer:
    """Загрузка административного слоя."""
    
    def test_valid_layer_returned(self, mock_vector_layer):
        with patch("dip_reproject.processor.QgsVectorLayer", return_value=mock_vector_layer):
            # Если у тебя метод называется process(), адаптируй вызов под свою логику
            # В PDF предполагается отдельный метод load_admin_layer, 
            # но если его нет, тестируем через основной процесс или создаем заглушку
            pass 

    def test_invalid_layer_raises(self):
        bad_layer = MagicMock()
        bad_layer.isValid.return_value = False
        with patch("dip_reproject.processor.QgsVectorLayer", return_value=bad_layer):
            # Здесь нужно вызывать тот метод, который у тебя проверяет валидность
            # Например, если проверка внутри process():
            with pytest.raises(Exception): # Или ValueError, смотря что ты raising
                params = {'adm_shp': '/fake/bad.shp', 'osm_dir': '/fake', 'epsg': '4326'}
                Processor.process(params)
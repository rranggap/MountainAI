import torch
import logging
from backend.ai.loaders.base_loader import BaseLoader

logger = logging.getLogger("mountainai.ai.yolo")

class YOLOLoader(BaseLoader):
    """
    Loader khusus untuk model deteksi objek YOLO dengan manajemen VRAM yang aman.
    """

    def load_model(self) -> None:
        try:
            import ultralytics
            ultralytics.checks(verbose=False)
            from ultralytics import YOLO

            logger.info("Memuat model YOLO dari %s ke perangkat %s", self.model_path, self.device)
            self.model = YOLO(self.model_path)
            self.model.to(self.device)
        except Exception as e:
            logger.error("Gagal memuat model YOLO: %s", str(e))
            raise

    def predict(self, input_data, **kwargs):
        if not self.model:
            raise RuntimeError("Model YOLO belum dimuat. Jalankan load_model() terlebih dahulu.")
        
        # Eksekusi inferensi
        results = self.model(input_data, **kwargs)
        return results

    def unload_model(self) -> None:
        if self.model:
            del self.model
            self.model = None
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
                torch.cuda.ipc_collect()
            logger.info("Model YOLO berhasil dilepas dari memori dan VRAM dibersihkan.")
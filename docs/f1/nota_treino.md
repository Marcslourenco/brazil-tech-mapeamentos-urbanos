# Nota do treino baseline — F1

- Ambiente: Google Colab, conta do projeto, GPU T4 gratuita.
- Modelo: yolo11n, imgsz 640, 13 classes (placa_danificada excluída do
  baseline por bbox full-frame; ver ADR-002).
- Early stopping na época 94; melhor época 74.
- Sessão caiu na época 13; treino retomado via resume de last.pt.
- mAP50 geral: 0,761.
- Validação sobre os datasets de origem; held-out real de ruas de Jaú
  segue PENDENTE (depende da rota de captura).
- Pesos (best.pt/ONNX/TFLite) e dataset permanecem privados; hashes em
  hashes_baseline.txt.

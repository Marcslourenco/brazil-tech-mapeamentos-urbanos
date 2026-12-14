# Padroes Reutilizaveis — Inventario Inicial (seed F0; Muse completa com evidencia)
Regra B4: preferir componente mantido e pronto a reescrever; documentar decisao.
Fora do escopo do MVP: apenas registro (B5).

| Padrao | Fonte | Uso no Brazil Tech | Outras frentes (registro) |
|---|---|---|---|
| Contagem por zona/linha com rastreamento (ObjectCounter/RegionCounter) | Ultralytics Solutions; Viet Nguyen (Apple Counter) | contar arvores/eventos 1x por passada; dedup | agro: frutos em esteira, sacas, cabecas; logistica: paletes |
| Auto-anotacao SAM em poucos keyframes -> treina YOLO -> propaga no video | Viet Nguyen; Smart Annotation da Platform (SAM/VLM gratuitos) | bootstrap do dataset das rotas de Jau a custo ~zero | qualquer coleta de video propria |
| Escala local por faixas tracejadas (pixel->metro sem calibracao fixa) | Viet Nguyen (Speed Estimation); guia oficial speed-estimation | porte/altura de arvores; refino de posicao GPS | velocidade/trafego municipal |
| Kalman + Hungarian + Savitzky-Golay | Viet Nguyen (PickleBallVisualizer) | tracks estaveis sob oclusao; suavizacao de telemetria | rastreamento em video industrial |
| Segmentacao de buracos/fissuras (mascara > caixa) + area/severidade | Viet Nguyen (Pothole seg); FarzadNekouee; tamagusko; Kaggle pothole-seg | buraco_asfalto com area m2 e severidade; relatorio por rua | inspecao de piso/pavimento industrial |
| Contagem por regiao nomeada (RegionCounter) / ocupacao de vagas | Ultralytics parking-management | eventos por bairro/praca; cobertura por trecho | estacionamentos, patios, vagas publicas |

## Leitura dirigida (obrigatoria F1/F3)
- docs.ultralytics.com/solutions ; /guides/object-counting ; /guides/region-counting
- docs.ultralytics.com/guides/speed-estimation ; /guides/parking-management
- github.com/ultralytics/ultralytics (pasta solutions)
- github.com/vietnh1009 (todos os repos publicos) + posts LinkedIn listados no ADENDO 2 B3
- github.com/FarzadNekouee/YOLOv8_Pothole_Segmentation_Road_Damage_Assessment
- github.com/tamagusko/pothole-detection
Licencas e proveniencia de tudo que for aproveitado: datasets_registry.csv.

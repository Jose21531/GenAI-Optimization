# Evidencia del entrenamiento original (Entrega 2)

Archivos entregados por José el 29-11-2026. Son copias sin modificar.

| Archivo | Contenido |
|---|---|
| `manifest.json` | Identidad del entrenamiento final `user_only_run01`: modelo, revisión, hiperparámetros, versiones, GPU (Tesla T4) y los 1050 IDs. `dataset_sha256` coincide con `../../datos/or_sft_dataset_v1_2_final.zip`. |
| `train_metrics.json` | Resumen de la corrida: 131 pasos, 981,9 s, `train_loss` 0,1054 y 9,04 GiB reservados. **No trae la pérdida por paso.** |
| `LEEME_curva_loss.txt` | Dónde puede estar el historial de pérdida original (`trainer_log_history.json` en el Drive de la cuenta que entrenó). |
| `dataset_review.md` | Revisión independiente del dataset: integridad, longitudes, máscara de pérdida y matices de las referencias. |

Paquete del dataset: `../../datos/or_sft_dataset_v1_2_final.zip`. Sus 11 archivos pasan `SHA256SUMS.txt`, y los 1050 pares de `Deliverable 2/data/train_1050_user_only.jsonl` son idénticos a los del paquete (verificado el 29-11-2026). La auditoría manual de José está en `AUDIT_50.md` dentro del ZIP.

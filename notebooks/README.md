# Notebook coverage guide

All 19 Phase 2 source-only notebooks are preserved unchanged. Four new notebooks are explicitly unexecuted, derived method guides; they are not additional experiments. Notebook folders retain their existing case to preserve links. No saved outputs, execution counts, attachments or subject metadata are allowed. Paths with * below denote filename patterns.

| Stage | Notebook coverage | Status | Reusable implementation/reference |
| --- | --- | --- | --- |
| Image group split/sanity/baselines | notebooks/Image/01_image_group_aware_split__*.ipynb; 02_03_*; 04_* | Executed evidence privately; source-only public copies | preprocessing/image.py; training/image_baselines.py |
| Image error analysis/gallery/diagnostics | notebooks/Image/05_*; 05B_*; 05C_* | Automated stages complete; manual gallery review pending | src/research/image/task05c_automated_analysis.py |
| Image ablations/ensemble | notebooks/Image/06_08_* | Completed validation comparisons | training/image_ablations.py |
| Image finalization/Grad-CAM/test | notebooks/Image/09_11_*; notebooks/explainability/T09_* | Saved final results; earlier manifest assertion retained privately | explainability/image.py |
| Conversation audit/freeze/features | notebooks/Conversation/*through_T13*; notebooks/conversation/T08E_T13_* | Freeze exists; record-specific freeze/review code private | preprocessing/conversation.py; split_validation.py |
| Conversation baselines/transformer/robustness | same mixed history; new module provenance | Six validation runs and T11 completed | training/conversation.py; src/research/conversation/conversation_robustness.py |
| Conversation T12/T13 | newest *through_T13* source history | Selected/test complete in saved evidence; no test runner added | evaluation/classification.py; stored aggregate reports |
| SMS T02/T03 | notebooks/SMS/sms_audit_*; notebooks/sms/T02_T06_* | Saved results complete; actual external reviewed trainer missing | training/sms_reference.py (reference only) |
| SMS T04/T05/T06 | mixed SMS/conversation history; notebooks/explainability/T05_* | Saved comparison/explanations/test complete | explainability/text.py |
| Early augmentation/random splits/embedding validation | notebooks/Image/archive_*; notebooks/Conversation/archive_* | Historical/superseded; not canonical test evidence | Retained source-only history |
| Empty/failed/template notebooks | Private archive only; public historical errors documented | Not treated as completed research | Private notebook guide |
| T14 selected conversation explanations; T15/T16; fusion | Roadmap only | Pending; no placeholder implementation | docs/architecture/ |

Exact original notebook/cell provenance for extracted modules: ../docs/reproducibility/code_provenance.json. Private executed notebooks preserve outputs; public copies intentionally omit sensitive/setup cells and retain historic limitations. Do not Run All.

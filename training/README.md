# Training and reproducibility

Training was completed in Colab before software integration. Phase 4 inspected and reconciled saved outputs; it did not rerun training. Use a separate working copy and lawful dataset access. Historical environment snapshots are preserved under research/results/original/*/environment*.json. Their versions differ from the tested inference environment; do not overwrite backend dependencies to match a Colab session.

## Execution order

1. `research/notebooks/00_Project_Setup.ipynb`
2. `research/notebooks/01_Dataset_Audit_EDA.ipynb`
3. `research/notebooks/02_Preprocessing_Feature_Engineering.ipynb`
4. `research/notebooks/03_Traditional_ML_Experiments.ipynb`
5. `research/notebooks/04_ANN_Experiments.ipynb`
6. `research/notebooks/05_Calibration_Risk_Assessment.ipynb`
7. `research/notebooks/06_SHAP_Final_Evaluation.ipynb`
8. `research/notebooks/Master_Prompt_5_Final_Packaging.ipynb`

Names and cell sources are preserved. Outputs/execution counts are cleared for publication. The notebooks mount Google Drive and expect `/content/drive/MyDrive/Insurance_Fraud_Detection` with the original numbered folders. Use `python training/scripts/prepare_workspace.py /path/to/private/Insurance_Fraud_Detection` to reconstruct the public parts, then supply the licensed CSV under 01_Dataset/. For Colab, choose the mounted Drive path. Run in order on a copy; original scripts can overwrite research outputs.

`training/requirements.txt` records the historical ANN environment, not a newly validated full training lock. Start with Python 3.13 as recorded, install those versions where available, and compare every notebook's environment report. Exact bitwise reproduction across hardware/library versions is not promised. Colab-specific drive mounting needs Colab; local Jupyter execution requires adapting only the environment/path setup in your own copy.

Preprocessing fits only on training rows. SMOTENC is training-only. Calibration fit and selection partitions are separate. Test data is for reporting, not retuning. The cost-sensitive model has later penalty-search outputs; retain experiment/configuration identifiers when comparing old histories.

Packaging scripts are preserved in scripts/original_packaging/. They expect the original Colab layout and saved prior notebook outputs. The master notebook drives packaging. After packaging, validate manifests and run the original ML validation tests with PHASE2_PACKAGE_ROOT pointing to the package root. Never replace the checked-in final packages during an exploratory training run.

Intermediate binary checkpoints and row-level outputs are retained privately in the original ZIP and are enumerated in the source inventory. Published configurations and training histories preserve their provenance. Generate a public source training archive using `python scripts/packaging/build_training_archive.py /path/out.zip`; it excludes raw data, private outputs and checkpoints. No GitHub Release upload is claimed unless separately recorded.
